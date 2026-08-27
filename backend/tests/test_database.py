import pytest
from sqlalchemy import select
from app.database.session import async_session_maker, init_db
from app.database.models import Merchant, MerchantPolicy

@pytest.mark.asyncio
async def test_database_initialization_and_crud():
    await init_db()
    
    async with async_session_maker() as session:
        # Create merchant
        merchant = Merchant(name="Test Merchant Corp", domain="testmerchant.com")
        session.add(merchant)
        await session.commit()
        await session.refresh(merchant)
        
        assert merchant.merchant_id.startswith("mer_")
        
        # Create merchant policy
        policy = MerchantPolicy(
            merchant_id=merchant.merchant_id,
            max_discount_percent=10.0,
            minimum_margin_percent=15.0
        )
        session.add(policy)
        await session.commit()
        await session.refresh(policy)
        
        assert policy.merchant_id == merchant.merchant_id
        assert policy.max_discount_percent == 10.0
        
        # Query
        stmt = select(MerchantPolicy).where(MerchantPolicy.merchant_id == merchant.merchant_id)
        result = await session.execute(stmt)
        fetched_policy = result.scalar_one_or_none()
        assert fetched_policy is not None
        assert fetched_policy.max_discount_percent == 10.0
