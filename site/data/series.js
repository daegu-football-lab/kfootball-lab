// 연재 글 목록입니다.
// ─────────────────────────────────────────────────────────────
// 이 파일은 export.py 가 만들지 않습니다. 사람이 직접 고칩니다.
// 블로그에 글을 발행하면 해당 항목의 url 에 주소를 붙여넣고
// status 를 "published" 로 바꾸세요. 그 외에는 손댈 필요가 없습니다.
//
//   status: "published" 발행됨 / "planned" 발행 전
//   tab   : 이 글의 차트·표가 있는 사이트 탭 (없으면 빈칸)
//           h=한눈에, b=연재 글, s=순위 분석, w=승격 확률, t=팀 비교, g=축구 백과, i=소개
//
// 여기에는 결과 숫자를 적지 않습니다. 숫자는 글과 각 탭에서 보여줍니다.
// ─────────────────────────────────────────────────────────────
window.KFL_SERIES = [
  {
    no: "프롤로그",
    title: "관중석의 감, 숫자로 확인해 보기로 했다",
    question: "관중석에서 맞히는 교체 타이밍, 기록으로 봐도 정말 맞을까?",
    date: "2026-09-29",
    status: "published",
    url: "https://blog.naver.com/d_citizen/224424718774",
    tab: ""
  },
  {
    no: "1편",
    title: "[분석 #1] K리그2 승격 경쟁, 대구FC는 어디쯤 서 있나",
    question: "경기 수가 다른 팀들을 공평하게 비교하면, 대구는 승격 경쟁에서 어디쯤인가?",
    date: "2026-10-01",
    status: "published",
    url: "https://blog.naver.com/d_citizen/224427099232",
    tab: "s"
  },
  {
    no: "2편",
    title: "[분석 #2] 상위 6팀, 남은 경기에서 누구를 만나나",
    question: "상위 6팀은 남은 경기에서 누구를 만나는가? 맞대결·홈 경기 수·상대 평균 순위로 본 잔여 일정",
    date: "2026-10-06",
    status: "published",
    url: "https://blog.naver.com/d_citizen/224431395907",
    tab: ""
  },
  {
    no: "3편",
    title: "[분석 #3] 점유율이 높으면 대구는 이길까",
    question: "공을 오래 가진 경기에서 대구는 더 많이 이겼을까? 감독별·스코어 상황별로 나눠 본 점유율",
    date: "2026-10-12",
    status: "published",
    url: "https://blog.naver.com/d_citizen/224439409834",
    tab: "t"
  },
  {
    no: "4편",
    title: "[분석 #4] 대구FC 홈 관중, 성적 따라 움직이나",
    question: "성적이 좋을 때 다음 홈경기 관중이 늘어날까?",
    date: "2026-10-15",
    status: "published",
    url: "https://blog.naver.com/d_citizen/224440405399",
    tab: ""
  },
  {
    no: "5편",
    title: "[분석 #5] 상위권만 만나면 작아진 대구FC, 1위 수원삼성을 만난다",
    question: "대구는 상위권 팀을 만났을 때와 나머지 팀을 만났을 때 기록이 어떻게 다른가?",
    date: "2026-10-30",
    status: "published",
    url: "https://blog.naver.com/d_citizen/224458298858",
    tab: ""
  },
  {
    no: "6편",
    title: "[분석 #6] 대구FC 교체 선수는 선발보다 공격포인트를 더 만들었을까",
    question: "교체로 들어온 선수의 90분당 공격포인트는 선발보다 높을까? 시즌 32경기로 다시 계산해 봤다",
    date: "2026-12-20",
    status: "published",
    url: "https://blog.naver.com/d_citizen/224524230158",
    tab: ""
  },
  {
    no: "7편",
    title: "[분석 #7] 9월의 예측, 얼마나 맞았나",
    question: "9월 말에 적어 둔 최종 순위 예측과 시즌이 끝난 뒤 실제 결과는 얼마나 달랐나?",
    date: "2026-12-23",
    status: "planned",
    url: "",
    tab: "w"
  }
];
