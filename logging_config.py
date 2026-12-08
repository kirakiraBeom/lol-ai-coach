import logging
import sys


def configure_logging(level=logging.INFO):
    """프로젝트 공통 로그 출력 방식을 설정한다."""

    logging.basicConfig(
        level=level,
        format=(
            "%(asctime)s | "
            "%(levelname)s | "
            "%(name)s | "
            "%(message)s"
        ),
        datefmt="%Y-%m-%d %H:%M:%S",
        stream=sys.stderr,
        force=True
    )
