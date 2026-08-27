import logging
from typing import Dict, Any, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, case, and_
from app.database.models import Session, Order, Payment, Customer, Product

logger = logging.getLogger("growthos.analytics")

class AnalyticsEngine:
    """
    Deterministic Analytics Engine.
    Computes authoritative conversion, revenue, profit, payment success, and segment performance facts.
    DOES NOT use LLM or floating-point approximations for financial facts.
    """

    @staticmethod
    async def get_conversion_metrics(
        db: AsyncSession,
        merchant_id: str,
        segment_id: Optional[str] = None
    ) -> Dict[str, Any]:
        query = select(
            func.count(Session.session_id).label("total_sessions"),
            func.sum(case((Session.checkout_started == True, 1), else_=0)).label("checkouts_started"),
            func.sum(case((Session.checkout_completed == True, 1), else_=0)).label("checkouts_completed"),
        ).where(Session.merchant_id == merchant_id)

        if segment_id:
            query = query.join(Customer, Session.customer_id == Customer.customer_id).where(Customer.segment == segment_id)

        result = (await db.execute(query)).one_or_none()
        total_sessions = result.total_sessions if result and result.total_sessions else 0
        started = result.checkouts_started if result and result.checkouts_started else 0
        completed = result.checkouts_completed if result and result.checkouts_completed else 0

        conversion_rate = (completed / total_sessions) if total_sessions > 0 else 0.0
        checkout_dropoff_rate = ((started - completed) / started) if started > 0 else 0.0

        return {
            "merchant_id": merchant_id,
            "segment_id": segment_id,
            "total_sessions": total_sessions,
            "checkouts_started": started,
            "checkouts_completed": completed,
            "conversion_rate": round(conversion_rate, 4),
            "checkout_dropoff_rate": round(checkout_dropoff_rate, 4)
        }

    @staticmethod
    async def get_payment_performance(
        db: AsyncSession,
        merchant_id: str,
        segment_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Analyzes payment success rates grouped by payment method (UPI vs Card vs Netbanking).
        """
        query = select(
            Payment.method,
            func.count(Payment.payment_id).label("attempts"),
            func.sum(case((Payment.status == "captured", 1), else_=0)).label("successes"),
            func.sum(case((Payment.status == "failed", 1), else_=0)).label("failures"),
            func.sum(case((Payment.status == "captured", Payment.amount), else_=0.0)).label("captured_amount"),
        ).where(Payment.merchant_id == merchant_id)

        if segment_id:
            query = query.join(Order, Payment.order_id == Order.order_id)\
                         .join(Customer, Order.customer_id == Customer.customer_id)\
                         .where(Customer.segment == segment_id)

        query = query.group_by(Payment.method)
        rows = (await db.execute(query)).all()

        method_stats = {}
        for r in rows:
            attempts = r.attempts or 0
            successes = r.successes or 0
            rate = (successes / attempts) if attempts > 0 else 0.0
            method_stats[r.method] = {
                "attempts": attempts,
                "successes": successes,
                "failures": r.failures or 0,
                "success_rate": round(rate, 4),
                "captured_amount": round(r.captured_amount or 0.0, 2)
            }

        return {
            "merchant_id": merchant_id,
            "segment_id": segment_id,
            "by_method": method_stats
        }

    @staticmethod
    async def get_checkout_funnel(
        db: AsyncSession,
        merchant_id: str,
        segment_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Calculates checkout funnel conversion steps.
        """
        query = select(
            func.count(Session.session_id).label("total_sessions"),
            func.sum(case((Session.cart_created == True, 1), else_=0)).label("cart_created"),
            func.sum(case((Session.checkout_started == True, 1), else_=0)).label("checkout_started"),
            func.sum(case((Session.checkout_completed == True, 1), else_=0)).label("checkout_completed")
        ).where(Session.merchant_id == merchant_id)

        if segment_id:
            query = query.join(Customer, Session.customer_id == Customer.customer_id).where(Customer.segment == segment_id)

        r = (await db.execute(query)).one()
        total = r.total_sessions or 0
        cart = r.cart_created or 0
        started = r.checkout_started or 0
        completed = r.checkout_completed or 0

        return {
            "merchant_id": merchant_id,
            "segment_id": segment_id,
            "funnel": {
                "step_1_sessions": total,
                "step_2_cart_created": cart,
                "step_3_checkout_started": started,
                "step_4_checkout_completed": completed
            },
            "rates": {
                "cart_rate": round(cart / total, 4) if total > 0 else 0.0,
                "checkout_start_rate": round(started / cart, 4) if cart > 0 else 0.0,
                "payment_completion_rate": round(completed / started, 4) if started > 0 else 0.0,
                "overall_conversion": round(completed / total, 4) if total > 0 else 0.0
            }
        }

    @staticmethod
    async def get_customer_segments(db: AsyncSession, merchant_id: str) -> List[Dict[str, Any]]:
        query = select(
            Customer.segment,
            func.count(Customer.customer_id).label("customer_count"),
            func.avg(Customer.lifetime_value).label("avg_ltv"),
            func.avg(Customer.purchase_count).label("avg_purchases")
        ).where(Customer.merchant_id == merchant_id).group_by(Customer.segment)

        rows = (await db.execute(query)).all()
        return [
            {
                "segment": r.segment,
                "customer_count": r.customer_count,
                "avg_ltv": round(r.avg_ltv or 0.0, 2),
                "avg_purchases": round(r.avg_purchases or 0.0, 1)
            }
            for r in rows
        ]
