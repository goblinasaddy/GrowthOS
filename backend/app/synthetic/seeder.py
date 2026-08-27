import random
import logging
from datetime import datetime, timedelta, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database.models import (
    Merchant, MerchantPolicy, Customer, Product, Session, Order, Payment
)

logger = logging.getLogger("growthos.seeder")

DEMO_MERCHANT_ID = "mer_demo_growthos"

async def seed_synthetic_merchant(db: AsyncSession, scale: str = "standard"):
    """
    Seeds a benchmark merchant with realistic historical transactions, customers, products,
    and payment method friction signals.
    """
    logger.info(f"Checking if demo merchant {DEMO_MERCHANT_ID} already exists...")
    existing = await db.execute(select(Merchant).where(Merchant.merchant_id == DEMO_MERCHANT_ID))
    if existing.scalar_one_or_none():
        logger.info("Demo merchant already seeded.")
        return DEMO_MERCHANT_ID

    logger.info("Seeding benchmark demo merchant...")
    rng = random.Random(42)
    now = datetime.now(timezone.utc)

    # 1. Merchant & Policy
    merchant = Merchant(
        merchant_id=DEMO_MERCHANT_ID,
        name="Apex Fashion & Electronics",
        domain="apexfashion.in"
    )
    db.add(merchant)

    policy = MerchantPolicy(
        merchant_id=DEMO_MERCHANT_ID,
        version=1,
        max_discount_percent=10.0, # Policy ceiling = 10%
        max_experiment_budget=100000.0,
        max_traffic_percent=30.0,
        max_experiment_duration_days=14,
        minimum_margin_percent=12.0, # 12% minimum margin floor
        approval_threshold=100000.0, # Financial impact threshold requiring human review
        allowed_experiment_types=[
            "payment_optimization", "checkout_optimization",
            "discount_optimization", "upsell_optimization"
        ]
    )
    db.add(policy)

    # 2. Product Catalog
    categories = ["Electronics", "Apparel", "Footwear", "Accessories"]
    products = []
    product_specs = [
        ("Wireless Noise-Canceling Headphones", "Electronics", 4999.0, 2700.0, 0.46),
        ("Ergonomic Mechanical Keyboard", "Electronics", 3499.0, 1900.0, 0.45),
        ("Ultra-wide Curved Gaming Monitor", "Electronics", 24999.0, 16000.0, 0.36),
        ("Premium Leather Backpack", "Accessories", 2999.0, 1200.0, 0.60),
        ("Smart Fitness Watch Series 5", "Electronics", 7999.0, 4800.0, 0.40),
        ("Performance Running Shoes", "Footwear", 3999.0, 2000.0, 0.50),
        ("Cotton Casual Slim Fit Shirt", "Apparel", 1499.0, 600.0, 0.60),
        ("Minimalist Aluminum Laptop Stand", "Accessories", 1299.0, 500.0, 0.61),
    ]

    for name, cat, price, cost, margin in product_specs:
        prod = Product(
            merchant_id=DEMO_MERCHANT_ID,
            category=cat,
            name=name,
            price=price,
            cost=cost,
            margin=margin,
            inventory=500
        )
        db.add(prod)
        products.append(prod)

    await db.flush()

    # 3. Customer Segments
    segments = [
        "mobile_returning_high_value", # Targeted opportunity segment!
        "desktop_new_user",
        "mobile_new_user",
        "cart_abandoner_high_intent",
        "electronics_buyers"
    ]

    customers = []
    num_customers = 1500 if scale == "standard" else 300
    for i in range(num_customers):
        segment = rng.choice(segments)
        cust = Customer(
            merchant_id=DEMO_MERCHANT_ID,
            segment=segment,
            signup_date=now - timedelta(days=rng.randint(30, 365)),
            device="mobile" if "mobile" in segment or rng.random() < 0.7 else "desktop",
            customer_type="returning" if "returning" in segment else "new",
            lifetime_value=rng.uniform(1000.0, 45000.0),
            purchase_count=rng.randint(1, 15)
        )
        db.add(cust)
        customers.append(cust)

    await db.flush()

    # 4. Generate Historical Sessions, Orders & Payments (Modeling Payment Method Anomaly)
    logger.info("Generating historical transactions with payment friction signal...")
    num_sessions = 5000 if scale == "standard" else 800

    for i in range(num_sessions):
        cust = rng.choice(customers)
        prod = rng.choice(products)
        cart_val = prod.price * rng.choice([1, 1, 1, 2])
        days_ago = rng.uniform(0.1, 90.0)
        session_time = now - timedelta(days=days_ago)

        sess = Session(
            merchant_id=DEMO_MERCHANT_ID,
            customer_id=cust.customer_id,
            device=cust.device,
            cart_created=True,
            checkout_started=True,
            checkout_completed=False,
            cart_value=cart_val,
            duration_seconds=rng.randint(60, 600),
            created_at=session_time
        )
        db.add(sess)
        await db.flush()

        # Simulate Checkout conversion
        is_target_segment = (cust.segment == "mobile_returning_high_value")
        
        # Payment method preference and friction
        if is_target_segment:
            # Target segment disproportionately attempts Card payments and suffers low card success!
            pay_method = "card" if rng.random() < 0.75 else "upi"
        else:
            pay_method = "upi" if rng.random() < 0.65 else "card"

        # Payment success probability modeling signal
        if pay_method == "upi":
            pay_success = rng.random() < 0.889 # 88.9% UPI success
        else: # card
            pay_success = rng.random() < 0.712 # 71.2% Card success for target segment

        order_status = "paid" if pay_success else "failed"

        order = Order(
            merchant_id=DEMO_MERCHANT_ID,
            customer_id=cust.customer_id,
            session_id=sess.session_id,
            items=[{"product_id": prod.product_id, "quantity": 1, "unit_price": prod.price}],
            cart_value=cart_val,
            discount_amount=0.0,
            final_amount=cart_val,
            status=order_status,
            created_at=session_time
        )
        db.add(order)
        await db.flush()

        if pay_success:
            sess.checkout_completed = True

        payment = Payment(
            merchant_id=DEMO_MERCHANT_ID,
            order_id=order.order_id,
            amount=cart_val,
            method=pay_method,
            status="captured" if pay_success else "failed",
            failure_reason=None if pay_success else "card_authorization_timeout",
            razorpay_payment_id=f"pay_rzp_demo_{i:06d}",
            created_at=session_time
        )
        db.add(payment)

    await db.commit()
    logger.info(f"Synthetic merchant {DEMO_MERCHANT_ID} seeded successfully with {num_sessions} sessions!")
    return DEMO_MERCHANT_ID
