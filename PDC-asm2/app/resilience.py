from __future__ import annotations


STUDENT_ID = "BSCS23003"
STUDENT_HEADER = "X-Student-ID"


def inject_student_header(headers: dict[str, str]) -> dict[str, str]:
    headers[STUDENT_HEADER] = STUDENT_ID
    return headers