"""自定义异常"""


class BusinessException(Exception):
    """业务异常基类"""
    def __init__(self, code: int = 400, message: str = "业务异常"):
        self.code = code
        self.message = message
        super().__init__(message)


class NotFoundException(BusinessException):
    """资源不存在"""
    def __init__(self, message: str = "资源不存在"):
        super().__init__(code=404, message=message)


class ForbiddenException(BusinessException):
    """无权限"""
    def __init__(self, message: str = "无权限访问"):
        super().__init__(code=403, message=message)


class ConflictException(BusinessException):
    """资源冲突"""
    def __init__(self, message: str = "资源冲突"):
        super().__init__(code=409, message=message)


class UnauthorizedException(BusinessException):
    """未认证"""
    def __init__(self, message: str = "未认证或Token已过期"):
        super().__init__(code=401, message=message)
