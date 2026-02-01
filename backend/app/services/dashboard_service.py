"""
Dashboard Service
"""

from typing import List, Optional
from uuid import UUID
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.dashboard import Dashboard, DashboardWidget
from app.schemas.dashboard import DashboardCreate, DashboardUpdate, DashboardWidgetCreate
from app.services.base_service import BaseService


class DashboardService(BaseService[Dashboard]):
    """Service for dashboard operations"""
    
    def __init__(self):
        super().__init__(Dashboard)
    
    async def get_by_title(
        self,
        db: AsyncSession,
        tenant_id: UUID,
        title: str
    ) -> Optional[Dashboard]:
        """Get dashboard by title"""
        result = await db.execute(
            select(Dashboard).where(
                Dashboard.tenant_id == tenant_id,
                Dashboard.title == title
            )
        )
        return result.scalar_one_or_none()
    
    async def get_with_widgets(
        self,
        db: AsyncSession,
        dashboard_id: UUID
    ) -> Optional[Dashboard]:
        """Get dashboard with widgets loaded"""
        result = await db.execute(
            select(Dashboard)
            .options(selectinload(Dashboard.widgets))
            .where(Dashboard.id == dashboard_id)
        )
        return result.scalar_one_or_none()
    
    async def create_dashboard(
        self,
        db: AsyncSession,
        tenant_id: UUID,
        dashboard_in: DashboardCreate
    ) -> Dashboard:
        """Create new dashboard"""
        dashboard_data = dashboard_in.model_dump(exclude={"widgets"})
        dashboard = Dashboard(tenant_id=tenant_id, **dashboard_data)
        db.add(dashboard)
        await db.flush()
        
        # Create widgets if provided
        if dashboard_in.widgets:
            for widget_in in dashboard_in.widgets:
                widget = DashboardWidget(
                    dashboard_id=dashboard.id,
                    **widget_in.model_dump()
                )
                db.add(widget)
        
        await db.flush()
        await db.refresh(dashboard)
        return dashboard
    
    async def update_dashboard(
        self,
        db: AsyncSession,
        dashboard_id: UUID,
        dashboard_in: DashboardUpdate
    ) -> Optional[Dashboard]:
        """Update dashboard"""
        dashboard = await self.get_by_id(db, dashboard_id)
        if dashboard:
            update_data = dashboard_in.model_dump(exclude_unset=True)
            for key, value in update_data.items():
                setattr(dashboard, key, value)
            await db.flush()
            await db.refresh(dashboard)
        return dashboard
    
    async def get_dashboards_by_tenant(
        self,
        db: AsyncSession,
        tenant_id: UUID,
        page: int = 0,
        page_size: int = 20,
        text_search: Optional[str] = None
    ) -> tuple[List[Dashboard], int]:
        """Get paginated list of dashboards by tenant"""
        query = select(Dashboard).where(Dashboard.tenant_id == tenant_id)
        count_query = select(func.count()).select_from(Dashboard).where(
            Dashboard.tenant_id == tenant_id
        )
        
        if text_search:
            search_filter = Dashboard.title.ilike(f"%{text_search}%")
            query = query.where(search_filter)
            count_query = count_query.where(search_filter)
        
        # Get total count
        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0
        
        # Get page data
        query = query.offset(page * page_size).limit(page_size)
        result = await db.execute(query)
        dashboards = list(result.scalars().all())
        
        return dashboards, total
    
    async def assign_to_customer(
        self,
        db: AsyncSession,
        dashboard_id: UUID,
        customer_id: UUID
    ) -> Optional[Dashboard]:
        """Assign dashboard to customer"""
        dashboard = await self.get_by_id(db, dashboard_id)
        if dashboard:
            if dashboard.assigned_customers is None:
                dashboard.assigned_customers = []
            if str(customer_id) not in [str(c) for c in dashboard.assigned_customers]:
                dashboard.assigned_customers.append(str(customer_id))
            await db.flush()
            await db.refresh(dashboard)
        return dashboard
    
    async def unassign_from_customer(
        self,
        db: AsyncSession,
        dashboard_id: UUID,
        customer_id: UUID
    ) -> Optional[Dashboard]:
        """Unassign dashboard from customer"""
        dashboard = await self.get_by_id(db, dashboard_id)
        if dashboard and dashboard.assigned_customers:
            dashboard.assigned_customers = [
                c for c in dashboard.assigned_customers if str(c) != str(customer_id)
            ]
            await db.flush()
            await db.refresh(dashboard)
        return dashboard
    
    # Widget operations
    async def add_widget(
        self,
        db: AsyncSession,
        dashboard_id: UUID,
        widget_in: DashboardWidgetCreate
    ) -> DashboardWidget:
        """Add widget to dashboard"""
        widget = DashboardWidget(
            dashboard_id=dashboard_id,
            **widget_in.model_dump()
        )
        db.add(widget)
        await db.flush()
        await db.refresh(widget)
        return widget
    
    async def update_widget(
        self,
        db: AsyncSession,
        widget_id: UUID,
        widget_in: DashboardWidgetCreate
    ) -> Optional[DashboardWidget]:
        """Update widget"""
        result = await db.execute(
            select(DashboardWidget).where(DashboardWidget.id == widget_id)
        )
        widget = result.scalar_one_or_none()
        
        if widget:
            update_data = widget_in.model_dump(exclude_unset=True)
            for key, value in update_data.items():
                if value is not None:
                    setattr(widget, key, value)
            await db.flush()
            await db.refresh(widget)
        return widget
    
    async def delete_widget(
        self,
        db: AsyncSession,
        widget_id: UUID
    ) -> bool:
        """Delete widget"""
        result = await db.execute(
            select(DashboardWidget).where(DashboardWidget.id == widget_id)
        )
        widget = result.scalar_one_or_none()
        
        if widget:
            await db.delete(widget)
            await db.flush()
            return True
        return False


# Create singleton instance
dashboard_service = DashboardService()
