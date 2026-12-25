"""Django project package configuration."""

from django.apps import AppConfig


class ProjectConfig(AppConfig):
    """检查数据库配置并挂接 bkpaas_auth 会话用户恢复补丁。"""

    name = "config"

    def ready(self) -> None:
        from django.conf import settings
        from django.core.exceptions import ImproperlyConfigured

        # 测试设置可能同时覆盖 DATABASES 和 MYSQL_ENABLED，因此从模板原始设置判断是否注入了 MySQL。
        from .settings import MYSQL_ENABLED

        if MYSQL_ENABLED and any(
            db.get("ENGINE") == "django.db.backends.sqlite3" for db in settings.DATABASES.values()
        ):
            raise ImproperlyConfigured("MySQL is enabled. SQLite is not supported, including in tests.")

        if settings.BKPAAS_ENVIRONMENT:
            # 补丁 Django AuthenticationMiddleware.get_user，使 bkpaas_auth 能从会话恢复用户而不重复验票。
            from bkpaas_auth.monkey import patch_middleware_get_user

            patch_middleware_get_user()
