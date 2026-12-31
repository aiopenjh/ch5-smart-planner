"""LangGraph 체크포인트 테이블을 만든다. DB를 처음 준비할 때 한 번 실행한다."""
from langgraph.checkpoint.postgres import PostgresSaver

from shared.infra.database import db_manager

if __name__ == "__main__":
    with PostgresSaver.from_conn_string(db_manager.db_url) as saver:
        saver.setup()
    print("체크포인트 테이블 준비 완료")
