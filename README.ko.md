# Reference Atlas

[English](README.md)

공개 저장소 일곱 곳은 문서에 논문, 오픈소스, 표준, 공식 문서를 인용합니다. 모두 Technoetic이 만드는 코딩 에이전트(Claude Code·Codex)용 플러그인입니다. 이 지도는 그 자료를 한 건씩 모아, 인용한 줄과 어디에 썼는지를 함께 보여 줍니다. 가장 큰 쓰임은 한 가지 질문입니다. **이 자료를 이미 참고했나, 했다면 어디에 썼나?**

**[지도 열기](https://technoetic.github.io/reference-atlas/)** · [모든 자료 목록](https://technoetic.github.io/reference-atlas/s/) · [JSON](https://technoetic.github.io/reference-atlas/data/catalog.json) · [CSV](https://technoetic.github.io/reference-atlas/data/catalog.csv)

앱과 설명은 한국어입니다. 자료의 제목과 인용문은 원문 그대로 둡니다.

| 저장소 | 하는 일 |
|---|---|
| [Agentic Vault](https://github.com/Technoetic/agentic-vault) | 코딩 에이전트가 세션이 바뀌어도 이어 쓰는 파일 기반 기억 |
| [Semantic Crosscheck](https://github.com/Technoetic/semantic-crosscheck) | 온톨로지, 시맨틱 레이어, PostgreSQL 데이터베이스가 서로 맞는지 대조 |
| [Node PG Defense](https://github.com/Technoetic/node-pg-defense) | Node.js와 PostgreSQL의 SQL 주입 방어와 양자내성 TLS 규칙 |
| [Decision Router](https://github.com/Technoetic/decision-router) | 요청에 맞는 판단 모델이나 도구 찾기 |
| [EPCIS & CBV](https://github.com/Technoetic/epcis-cbv) | PostgreSQL에서 GS1 EPCIS 2.0으로 제조 이력 추적 |
| [BarcodeQA](https://github.com/Technoetic/bqa) | 제조 라벨의 1차원·2차원 바코드 검증과 판독 |
| [Agent CLI Kit](https://github.com/Technoetic/agent-cli-kit) | 코딩 에이전트용 읽기 전용 원격 쿼리 CLI 설계·스캐폴드·실행·감사 |

## 자료 찾기

[출처 탐색](https://technoetic.github.io/reference-atlas/?view=sources)에서 저장소, 종류, 주제별로 자료를 좁힐 수 있습니다. [논문 예시](https://technoetic.github.io/reference-atlas/?view=sources&q=arXiv+2502.12110)처럼 주소의 `q` 값으로 제목, 웹 주소, arXiv 번호, DOI, GitHub 주소, RFC·ISO·CVE 번호를 공유할 수도 있습니다. 한 논문의 arXiv·DOI·학회·PubMed 주소는 같은 논문으로 확인된 것이면 한 카드로 이어집니다. `EPCIS`처럼 저장소 이름을 지정하면 그 저장소가 참고한 자료가 나옵니다. 그 밖의 말은 제목, 설명, 인용문에서 찾고, 한국어와 영어를 모두 알아봅니다.

터미널에서는 Git과 Python 3.10 이상만 있으면 됩니다. `python`을 찾지 못하면 `python3`로 적습니다. 아래 명령은 그림을 빼고 스크립트만 받습니다.

```sh
git clone --depth 1 --filter=blob:none --sparse https://github.com/Technoetic/reference-atlas
cd reference-atlas
git sparse-checkout set scripts src/core
python -X utf8 scripts/check_references.py --published --url "https://arxiv.org/pdf/2502.12110v7"
```

`--published`는 지금 공개된 목록을 내려받습니다. 찾는 자료의 이름이나 주소는 어디로도 보내지 않습니다. 터미널에서는 주소, 번호, 이름만 견줍니다. 주제로 찾을 때는 사이트를 쓰세요. 여러 자료를 한꺼번에 물을 때는 한 줄에 하나씩 적은 파일을 `--input 파일`로 넘깁니다.

답은 `[known]`처럼 아래 낱말 가운데 하나로 시작합니다.

| 답 | 뜻 |
|---|---|
| `known` | 주소나 번호가 목록의 자료와 같습니다. |
| `possible` | 가까운 자료가 있습니다. 이름이 비슷하거나, 다른 판이거나, 같은 자료나 규격을 다룬 쪽이거나, 긴 글 속에 아는 주소가 들어 있습니다. 열어서 견주어 보세요. |
| `cited` | 카드는 없지만 그 자료나 다른 판이 저장소의 문서나 코드에 나옵니다. 답에 그 줄이 들어 있습니다. |
| `not_found` | 이 목록에 없습니다. 새로운 자료라는 증거는 아닙니다. |
| `invalid` | 자료로 알아볼 수 없는 입력입니다. |

종료 코드는 모두 답했으면 `0`, 목록을 읽지 못했으면 `2`, `invalid`가 있으면 `4`입니다. `--fail-on-known`을 붙이면 이미 참고한 자료(`known`)가 하나라도 있을 때 `3`이고, `invalid`가 함께 있어도 `3`입니다.

프로그램에서 쓸 때는 `--json`을 붙입니다. 답과 오류가 모두 JSON으로 나옵니다. 출력은 UTF-8입니다. Windows PowerShell 5.1에서 출력을 다른 명령으로 넘기면 한글이 깨지니 `--ascii`를 더하세요. 한글을 부호로 바꿔 적습니다.

## 카드에 적힌 것

- **무엇인지:** 제목, 종류, 연도, 논문의 첫 저자, 한 문장 설명.
- **어디에 썼는지:** 저장소마다 짧은 설명과 쓰임 다섯 가지(반영, 일부 반영, 비교·검토, 배경, 도구·시험 자료) 가운데 하나.
- **근거:** 인용한 줄. 고정한 커밋의 파일과 줄로 이어지므로 저장소가 바뀌어도 같은 글이 열립니다.

## 카드로 알 수 없는 것

- 저장소 일곱 곳의 공개 문서에 적힌 자료와 번호, 코드에 적힌 규격·취약점 번호만 있습니다. 읽었지만 적지 않은 자료는 없습니다.
- 인용했다는 기록은 코드를 가져왔거나 결과를 재현했다는 증거가 아닙니다.
- 한국어 설명은 AI 모델이 인용문을 읽고 썼고, 다른 AI 실행과 시험으로 확인했습니다. 자료의 저자가 검토한 글이 아니며 틀릴 수 있습니다. 인용문은 원문을 그대로 옮긴 것이니 인용문을 먼저 믿으세요.
- 카드 그림은 이해를 돕는 그림입니다. 자료에 실린 그림이 아닙니다.

## 최신으로 지키는 방법

- **매일:** 저장소 일곱 곳의 새 릴리스를 찾아 인용 링크를 새 판으로 옮기고, 인용문을 하나씩 원래 문서와 대조합니다.
- **매주:** 모든 자료의 주소가 아직 열리는지 묻습니다.
- 사람이 정해야 할 일이 있으면 [이슈 하나](https://github.com/Technoetic/reference-atlas/issues?q=label%3Aatlas-audit)에 적습니다. 새 자료는 저절로 들어가지 않고 풀 리퀘스트로만 들어갑니다.
- [안내 화면](https://technoetic.github.io/reference-atlas/?view=about)에서 저장소마다 어느 판을 읽었는지, 더 새로운 판이 나왔는지 볼 수 있습니다.

## 틀린 내용 알리기

[무엇이 틀렸는지 알려 주세요](https://github.com/Technoetic/reference-atlas/issues/new/choose). 한국어와 영어 모두 됩니다. 카드마다 있는 '틀린 내용 알리기'를 누르면 그 자료가 채워진 양식이 열립니다. 보안 문제는 [SECURITY.md](SECURITY.md)를 봐 주세요.

## 이용 조건

코드, 한국어 설명, 그림은 [MIT 조건](LICENSE)으로 쓸 수 있습니다. 자료의 제목과 인용문은 각 원저작자의 것입니다. 이 지도를 인용할 때는 GitHub의 "Cite this repository"를 쓰고, JSON의 `updatedAt`에 적힌 날짜를 덧붙이세요. 자주 바뀌므로, 그때 본 그대로를 보여 줘야 하면 커밋 주소를 적으세요.

JSON과 CSV의 칸은 [docs/data.md](docs/data.md)에 모두 설명해 두었고, 2026년 12월 25일에 바뀐 것도 거기에 적었습니다(영어).

## 고치고 만들기

Python 3.10 이상과 Node.js 24 이상이 필요하고, 따로 설치할 것은 없습니다.

```sh
python -X utf8 -m unittest discover -s tests -p "test_*.py"
node --test
node scripts/build.mjs
python -m http.server --bind 127.0.0.1 --directory dist 8000
```

마지막 명령을 실행하면 http://127.0.0.1:8000/ 에서 빌드한 사이트를 볼 수 있습니다. 새 카드 그림을 그릴 때만 다른 패키지가 필요합니다.

- [AGENTS.md](AGENTS.md): 자료를 넣거나 고치는 법과 모든 변경이 지킬 규칙(영어)
- [docs/art-studio.md](docs/art-studio.md): 카드 그림(영어)
- [RESEARCH_POLICY.md](RESEARCH_POLICY.md): 자료를 권하기 전에 확인할 것(영어)
