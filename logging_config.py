import logging
import sys

def configure_logging():
    """ 프로젝트의 기본 로그 출력 방식을 설정한다. """

    logging.basicConfig(
        level=logging.INFO,
        format="[%(levelname)s] %(name)s: %(message)s",
        stream=sys.stderr
    )