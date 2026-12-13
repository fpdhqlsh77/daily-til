"""매일 개발 팁 하나를 골라 logs/YYYY/MM-DD.md 로 기록합니다.

GitHub Actions(.github/workflows/daily.yml)가 하루 한 번 실행합니다.
"""
import datetime
import os
from zoneinfo import ZoneInfo

TIPS = [
    ("Git", "git commit 만으로는 GitHub에 반영되지 않는다. git push 까지 해야 원격 저장소와 잔디에 나타난다."),
    ("Git", "git status 는 지금 어떤 파일이 수정·스테이징됐는지 보여준다. 커밋 전에 습관처럼 확인하자."),
    ("Git", "git add -p 를 쓰면 변경 내용을 덩어리(hunk) 단위로 골라서 스테이징할 수 있다."),
    ("Git", "git log --oneline --graph 로 브랜치 흐름을 한눈에 볼 수 있다."),
    ("Git", "git commit --amend 는 마지막 커밋의 메시지나 내용을 고친다. 이미 push한 커밋에는 쓰지 않는 게 안전하다."),
    ("Git", "git stash 는 작업 중인 변경을 잠시 치워 두고, git stash pop 으로 다시 꺼낸다."),
    ("Git", "git switch -c 브랜치명 으로 새 브랜치를 만들고 바로 이동한다. (예전 방식: git checkout -b)"),
    ("Git", "git restore 파일명 은 작업 디렉터리의 변경을 마지막 커밋 상태로 되돌린다."),
    ("Git", "git diff 는 스테이징 전 변경, git diff --staged 는 스테이징된 변경을 보여준다."),
    ("Git", ".gitignore 에 적은 파일은 Git이 추적하지 않는다. 비밀번호·API 키·빌드 결과물은 꼭 넣자."),
    ("Git", "좋은 커밋 메시지는 '무엇을 왜' 바꿨는지 한 줄로 요약한다. 예: 'fix: 로그인 시 빈 비밀번호 허용 버그 수정'"),
    ("Git", "merge 는 두 브랜치의 기록을 합치고, rebase 는 내 커밋을 상대 브랜치 끝으로 옮겨 기록을 일직선으로 만든다."),
    ("Git", "git revert 는 기존 커밋을 지우지 않고 '되돌리는 새 커밋'을 만든다. 공유된 브랜치에서 안전한 되돌리기 방법이다."),
    ("Git", "git reset --soft HEAD~1 은 마지막 커밋을 취소하되 변경 내용은 스테이징 상태로 남긴다."),
    ("Git", "git blame 파일명 으로 각 줄을 마지막으로 누가 언제 수정했는지 볼 수 있다."),
    ("GitHub", "Pull Request는 '내 변경을 합쳐 달라'는 요청이다. 코드 리뷰와 토론이 이 안에서 이뤄진다."),
    ("GitHub", "README.md 는 저장소의 첫인상이다. 무엇을, 왜, 어떻게 실행하는지를 적자."),
    ("GitHub", "Issue 는 버그·할 일·아이디어를 기록하는 곳이다. 커밋 메시지에 'fixes #3'을 쓰면 병합 시 3번 이슈가 자동으로 닫힌다."),
    ("GitHub", "GitHub Actions는 push·PR·예약 시간 같은 이벤트에 맞춰 자동으로 작업(테스트, 배포 등)을 실행한다."),
    ("GitHub", "fork 는 남의 저장소를 내 계정으로 복사하는 것, clone 은 저장소를 내 컴퓨터로 내려받는 것이다."),
    ("GitHub", "사용자명과 같은 이름의 저장소를 만들고 README를 쓰면 프로필 맨 위에 표시된다."),
    ("GitHub", "커밋 작성자 이메일이 GitHub 계정 이메일과 같아야 잔디에 기여로 잡힌다."),
    ("CS", "시간 복잡도 O(n)은 입력이 2배가 되면 실행 시간도 대략 2배가 된다는 뜻이다. O(n^2)은 4배가 된다."),
    ("CS", "스택은 나중에 넣은 것이 먼저 나오는 LIFO, 큐는 먼저 넣은 것이 먼저 나오는 FIFO 구조다."),
    ("CS", "해시 테이블은 키를 해시 함수로 변환해 평균 O(1)에 값을 찾는다. 파이썬 dict가 대표적이다."),
    ("CS", "이진 탐색은 정렬된 배열에서 절반씩 범위를 줄여 O(log n)에 값을 찾는다."),
    ("CS", "재귀 함수에는 반드시 종료 조건(base case)이 있어야 한다. 없으면 스택 오버플로가 난다."),
    ("CS", "프로세스는 실행 중인 프로그램, 스레드는 한 프로세스 안에서 메모리를 공유하며 실행되는 흐름이다."),
    ("CS", "HTTP 상태 코드: 2xx 성공, 3xx 리다이렉트, 4xx 클라이언트 오류, 5xx 서버 오류."),
    ("CS", "GET은 데이터를 조회하고, POST는 새 데이터를 만들 때 주로 쓴다. GET은 같은 요청을 여러 번 해도 결과가 같아야 한다(멱등성)."),
    ("CS", "DNS는 도메인 이름(github.com)을 IP 주소로 바꿔 주는 인터넷의 전화번호부다."),
    ("CS", "캐시는 자주 쓰는 데이터를 더 빠른 곳에 임시로 저장해 두는 것이다. CPU 캐시부터 브라우저 캐시까지 원리는 같다."),
    ("Python", "리스트 컴프리헨션: [x * 2 for x in nums if x > 0] 처럼 반복과 조건을 한 줄로 쓸 수 있다."),
    ("Python", "with open(...) as f: 를 쓰면 블록이 끝날 때 파일이 자동으로 닫힌다."),
    ("Python", "f-string: f'{name}님 안녕하세요' 처럼 문자열 안에 변수를 바로 넣을 수 있다."),
    ("Python", "enumerate(리스트)는 인덱스와 값을 함께 돌려준다. for i, v in enumerate(items):"),
    ("Python", "가상환경(python -m venv .venv)을 쓰면 프로젝트마다 패키지 버전을 따로 관리할 수 있다."),
    ("Python", "if __name__ == '__main__': 블록은 파일을 직접 실행할 때만 동작하고, import될 때는 실행되지 않는다."),
    ("JavaScript", "const는 재할당 불가, let은 재할당 가능한 변수다. var는 스코프 문제가 있어 잘 쓰지 않는다."),
    ("JavaScript", "=== 는 타입까지 비교하고, == 는 타입을 변환한 뒤 비교한다. 대부분 === 를 쓰자."),
    ("JavaScript", "async/await는 Promise를 동기 코드처럼 읽히게 해 준다. 에러는 try/catch로 잡는다."),
    ("JavaScript", "배열의 map은 각 요소를 변환한 새 배열을, filter는 조건에 맞는 요소만 담은 새 배열을 만든다."),
    ("터미널", "cd - 는 바로 전에 있던 디렉터리로 돌아간다."),
    ("터미널", "Ctrl+R 로 예전에 입력한 명령어를 검색할 수 있다."),
    ("터미널", "명령어 뒤에 --help 를 붙이면 대부분 사용법을 보여준다."),
    ("습관", "에러 메시지는 맨 아래 줄부터 읽자. 실제 원인이 가장 마지막에 적혀 있는 경우가 많다."),
    ("습관", "모르는 건 공식 문서를 먼저 보자. 블로그 글은 오래됐을 수 있다."),
    ("습관", "작게 자주 커밋하면 문제가 생겼을 때 어디서 잘못됐는지 찾기 쉽다."),
]

def main() -> None:
    tz = ZoneInfo(os.environ.get("TZ_NAME", "Asia/Seoul"))
    today = datetime.datetime.now(tz).date()
    category, tip = TIPS[today.toordinal() % len(TIPS)]

    path = os.path.join("logs", f"{today:%Y}", f"{today:%m-%d}.md")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# {today:%Y-%m-%d} 오늘의 개발 팁\n\n")
        f.write(f"**분야:** {category}\n\n")
        f.write(f"{tip}\n")
    print(f"wrote {path}: [{category}] {tip}")

if __name__ == "__main__":
    main()
