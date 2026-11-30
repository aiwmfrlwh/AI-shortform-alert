# api-server

국회 공식 API로 법안 정보와 제안이유를 가져와 엑셀, CSV, JSON으로 저장합니다.

```
pip install openpyxl
python fetch_bill.py 2218220
```

결과는 output 폴더에 생깁니다. 인증키 설정은 API_사용_가이드.md를 보세요.

자동 업데이트 때 함께 저장되는 것 (2026-11-28 추가)
- `output/bills.json`, `output/new_bills.json`: 법안마다 대표발의 의원(`lead_proposer`, `lead_mona`), 공동발의 의원(`co_proposers`, `co_mona`), 공동발의자 명단 링크(`member_list_url`)
- `output/raw/`: API 원본 응답(확인용). 법안이 바뀔 때만 새로 저장
- `output/members.json`: 현직 국회의원 명단(정당, 지역구, 선수, 소속 위원회). 국회의원 인적사항 API로 하루 한 번, 인증키가 있을 때만 받음. 웹앱 법안 상세의 "자세히 보기"가 의원코드로 이어 붙여 보여줌
- 첫 실행 뒤 `output/raw/raw_members_sample.json`에서 API 칸 이름(HG_NM, POLY_NM, ORIG_NM, REELE_GBN_NM, CMITS 등)이 맞는지 확인

쇼츠용 [자료] 파일 자동 생성 (GitHub Actions에서 실행할 때만)
- 추적 중인 법안마다 `bill-alert-app/shorts-template/data/<파일용 ID>.sources.md`를 만듭니다. 내 컴퓨터에서 실행하면 만들지 않습니다
- 파일용 ID는 `bills.txt`에서 의안번호 뒤에 적습니다(예: `2218220 privacy-law`). 없으면 `bill-<의안번호>`
- 국회 API 값(기본정보, 제안이유, 주요내용, 진행 단계)은 자동 생성 표시 사이에만 쓰고, 그 밖에 사람이 채운 기사 자료와 찬반 주장은 그대로 둡니다
- 자동 생성 표시가 없는 기존 파일(사람이 처음부터 쓴 파일)은 건드리지 않습니다
