from sqlalchemy import BigInteger, Boolean, Float, String
from sqlalchemy.orm import Mapped, mapped_column

from database.database import Base


class GoogleApp(Base):
    __tablename__ = "apps"

    app_id: Mapped[str] = mapped_column(String, primary_key=True, index=True)
    app_name: Mapped[str] = mapped_column(String, nullable=False)
    category: Mapped[str | None] = mapped_column(String, nullable=True)
    rating: Mapped[float | None] = mapped_column(Float, nullable=True)
    rating_count: Mapped[float | None] = mapped_column(Float, nullable=True)
    installs: Mapped[str | None] = mapped_column(String, nullable=True)
    minimum_installs: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    maximum_installs: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    free: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    price: Mapped[float | None] = mapped_column(Float, nullable=True)
    currency: Mapped[str | None] = mapped_column(String, nullable=True)
    size: Mapped[str | None] = mapped_column(String, nullable=True)
    minimum_android: Mapped[str | None] = mapped_column(String, nullable=True)
    developer_id: Mapped[str | None] = mapped_column(String, nullable=True)
    developer_website: Mapped[str | None] = mapped_column(String, nullable=True)
    developer_email: Mapped[str | None] = mapped_column(String, nullable=True)
    released: Mapped[str | None] = mapped_column(String, nullable=True)
    last_updated: Mapped[str | None] = mapped_column(String, nullable=True)
    content_rating: Mapped[str | None] = mapped_column(String, nullable=True)
    privacy_policy: Mapped[str | None] = mapped_column(String, nullable=True)
    ad_supported: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    in_app_purchases: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    editors_choice: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    scraped_time: Mapped[str | None] = mapped_column(String, nullable=True)
