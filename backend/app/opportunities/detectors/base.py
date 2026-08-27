from abc import ABC, abstractmethod
from typing import List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.opportunity import OpportunityCreate

class BaseOpportunityDetector(ABC):
    """
    Abstract base class for all GrowthOS Opportunity Detectors.
    """
    @property
    @abstractmethod
    def detector_name(self) -> str:
        pass

    @abstractmethod
    async def detect(self, db: AsyncSession, merchant_id: str) -> List[OpportunityCreate]:
        """
        Scans merchant analytics data and returns standardized candidate Opportunity objects.
        """
        pass
