from fastapi import HTTPException

class AppException(HTTPException):
    def __init__(self, status_code: int = 400, detail: str = "An error occurred", code: str = None):
        """
        code: opsiyonel, kendi hata kodun (ör: "TOKEN_EXPIRED")
        detail: kullanıcıya gösterilecek mesaj
        status_code: HTTP status kodu
        """
        self.code = code
        super().__init__(status_code=status_code, detail={"message": detail, "code": code})
