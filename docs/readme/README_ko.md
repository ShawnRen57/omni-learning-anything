<div align="center">

<img src="../../docs/assets/omni-wordmark-transparent.png" alt="Omni Learning Anything brush wordmark" width="520">

# Omni Learning Anything

[![Release](https://img.shields.io/github/v/release/ShawnRen57/omni-learning-anything?style=flat-square&color=237768&label=release)](https://github.com/ShawnRen57/omni-learning-anything/releases/latest)
[![Agent Skill](https://img.shields.io/badge/Agent-Skill-7c3aed?style=flat-square)](../../skills/omni-learning-anything/SKILL.md)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](../../skills/omni-learning-anything/references/setup.md)
[![Course languages](https://img.shields.io/badge/languages-10-0284c7?style=flat-square)](../../README.md#choose-your-learning-language)
[![Output formats](https://img.shields.io/badge/formats-4-0f766e?style=flat-square)](../../skills/omni-learning-anything/references/setup.md)
[![MIT License](https://img.shields.io/badge/license-MIT-2563eb?style=flat-square)](../../LICENSE)
[![Release downloads](https://img.shields.io/github/downloads/ShawnRen57/omni-learning-anything/total?style=flat-square&color=0891b2&label=downloads)](https://github.com/ShawnRen57/omni-learning-anything/releases)
[![GitHub stars](https://img.shields.io/github/stars/ShawnRen57/omni-learning-anything?style=flat-square&color=b7791f)](https://github.com/ShawnRen57/omni-learning-anything/stargazers)

[![PDF](https://img.shields.io/badge/PDF-B52632?style=flat)](#output-destinations)
[![HTML](https://img.shields.io/badge/HTML-C04A21?style=flat&logo=html5&logoColor=white)](#output-destinations)
[![DOCX](https://img.shields.io/badge/DOCX-245A9C?style=flat)](#output-destinations)
[![Markdown](https://img.shields.io/badge/Markdown-425367?style=flat&logo=markdown&logoColor=white)](#output-destinations)

[![Notion](https://img.shields.io/badge/Notion-191919?style=flat&logo=notion&logoColor=white)](#output-destinations)
[![Feishu](https://img.shields.io/badge/Feishu-245BDB?style=flat)](#output-destinations)
[![DingTalk](https://img.shields.io/badge/DingTalk-0067C7?style=flat)](#output-destinations)
[![Tencent Docs](https://img.shields.io/badge/Tencent%20Docs-1767B7?style=flat)](#output-destinations)
[![Obsidian (local)](https://img.shields.io/badge/Obsidian%20%28local%29-6D3BC2?style=flat&logo=obsidian&logoColor=white)](#output-destinations)

[English](../../README.md) · [简体中文](README_zh.md) · [日本語](README_ja.md) · [한국어](README_ko.md) · [Español](README_es.md) · [Français](README_fr.md) · [Deutsch](README_de.md) · [Português](README_pt.md) · [Русский](README_ru.md) · [العربية](README_ar.md)

**[v5.3.0 스킬 ZIP 다운로드](https://github.com/ShawnRen57/omni-learning-anything/releases/download/v5.3.0/omni-learning-anything-skill-v5.3.0.zip)**

[skills.sh](https://skills.sh/shawnren57/omni-learning-anything/omni-learning-anything) · [설치 채널](../../docs/distribution-channels.md)

</div>

135개 학습 자료 중에서 선택할 수 있습니다. 모국어로 외국어를 배우고 정답을 따로 제공하는 학습지로 연습하세요. 설명 그림에는 관찰할 부분과 질문이 함께 나옵니다. [자료 목록](../curated-learning-resources.md) · [외국어 학습 예시](../../examples/languages/README.md)

**막히는 공식 하나만 배워도 좋고, 관심 있는 주제를 내 속도에 맞춰 차근차근 공부해도 좋습니다.**

개념 하나, 책 한 장, 글 한 편으로 시작하세요. 가지고 있는 자료를 써도 됩니다. 전체 강좌를 들을 때는 먼저 학습 계획을 확인합니다.

**“하버드 긍정심리학을 배우고 싶어요”** 한 문장으로 시작할 수 있습니다. Agent는 원 강좌를 찾고 이미 전달한 정보를 활용해 계획에 필요한 내용만 추가로 확인합니다.

| 기능 | 설명 |
| --- | --- |
| [궁금한 내용만 한 수업으로](#instant-learning) | 궁금한 내용에 맞춘 그림과 예제가 담긴 학습 자료를 받습니다. 직접 풀어 보고 피드백도 요청할 수 있습니다. |
| 맞춤 학습 과정 | 관심사나 목표를 수준과 학습 시간에 맞춘 과정으로 바꿉니다. |
| [이어서 학습하기](#resume-learning) | 몇 과의 어느 부분까지 읽었는지, 무엇이 아직 어려운지 알려 주세요. 다음에 5분만 있어도 이어서 공부할 수 있습니다. |
| [내 답에 맞춰 달라지는 수업](#adaptive-learning) | 같은 개념을 다룬 여러 문제에서 내가 어떻게 답했는지 살펴보세요. 다른 상황에 적용해 보거나 원래 문제를 다시 풀 수 있습니다. |
| 학습 자료 목록 | 기존 학습 과정 67개와 추가 자료 68개를 담았습니다. 강좌, 책, 글, 강연의 원문과 이용 조건을 확인할 수 있습니다. |
| 모국어로 배우는 외국어 | 상황에 맞는 표현을 배운 뒤 뜻을 보고 외국어를 떠올리거나 그 반대로 연습합니다. 누적 복습지와 정답지는 따로 받습니다. |
| 중국 본토 교과서 | 초등학교부터 고등학교까지 1,949개 항목을 검색합니다. 권·단원·개념·공식을 고르고 학년에 맞는 설명과 원본 삽화를 봅니다. |
| 내 자료로 학습 | PDF, DOCX, EPUB, PPTX, HTML, Markdown, TXT, SRT, VTT의 페이지, 장 또는 시간대를 선택합니다. |
| 출처와 더 읽기 | 핵심 설명을 원문 위치나 확인한 웹 출처로 추적할 수 있습니다. |
| 강좌 계획 확인 | 전체 강좌를 시작하기 전에 날짜별 주제와 예상 시간을 검토하고 승인합니다. |
| 그림 읽기 | 눈금, 화살표, 같은 행에 놓인 예문을 단서로 질문에 답하고 출처를 확인합니다. |
| 10개 학습 언어 | 원본 언어와 별도로 선택합니다. 아랍어는 오른쪽에서 왼쪽으로 배치합니다. |
| 로컬 형식 | PDF, 오프라인 HTML, DOCX, Markdown. |
| 저장 위치 | 로컬 Obsidian이나 연결을 승인한 Notion, Feishu, DingTalk, Tencent Docs에 저장합니다. |
| 짧은 확인 문제 | 1~3개를 채팅 또는 지원되는 카드로 답합니다. 힌트, 건너뛰기, 이어 풀기를 지원합니다. |
| 답변 피드백 | 근거와 함께 맞은 점과 보완점을 설명하고, 답변 수정이나 판단 정정을 받습니다. |
| 학습 기록과 복습 | 답변을 토대로 시간 안에서 복습하고 기록을 요약·내보내기·삭제할 수 있습니다. |
| 계획 조정 | 목표나 답변을 바탕으로 조정을 제안하고, 확인 후 별도의 과정 버전을 만듭니다. |
| Anki 내보내기 | 복습 문항을 CSV로 내보냅니다. |
| 수업 자료 받기 | 아직 받지 않은 다음 수업 자료를 요청하세요. 예약을 지원하는 에이전트에서는 정기 발송을 멈추거나 재개할 수 있습니다. |
| 설치와 업데이트 | 호환 에이전트에서 설치와 인식을 확인합니다. 과정은 설치 폴더 밖에 보관합니다. |

<a id="examples"></a>

## 학습 자료 미리보기

| 크기가 같은 분수 | 수력 발전 | 영어 의문문 |
| --- | --- | --- |
| <a href="../assets/figures/equivalent-fractions-ko.png"><img src="../assets/figures/equivalent-fractions-ko.png" alt="같은 눈금에 맞춘 1/2, 2/4, 3/4 막대" width="270"></a> | <a href="../assets/figures/hydropower-ko.png"><img src="../assets/figures/hydropower-ko.png" width="270" alt="물의 흐름에서 수차를 거쳐 발전기로 이어지는 과정"></a> | <a href="../assets/figures/present-simple-ko.png"><img src="../assets/figures/present-simple-ko.png" width="270" alt="주어가 they 또는 she인 평서문과 의문문"></a> |
| 어떤 두 막대의 색칠한 부분이 같은 지점에서 끝나나요? | 수차에서 발전기로 전달되는 것은 무엇인가요? | She sings를 의문문으로 바꾸면 -s는 어떻게 되나요? |
| [OpenStax](https://openstax.org/books/prealgebra-2e/pages/4-1-visualize-fractions) | [미국 에너지부](https://www.energy.gov/cmei/water/how-hydropower-works) | [British Council](https://learnenglish.britishcouncil.org/free-resources/grammar/english-grammar-reference/present-simple) |

| 학습 주제 | 열어 볼 자료 |
| --- | --- |
| **궁금한 내용만 한 수업으로** | [직사각형의 둘레를 구할 때 왜 2를 곱할까요? 교과서 그림을 따라가 보세요.](../../examples/instant-learning/README.md#english) |
| 한 가지 개념을 세 상황에 적용하기 | [항공권 예약, 호텔 예약 취소, 경비 승인 문제 풀어 보기(중국어·영어)](../../examples/adaptive-learning/README.md#english) |
| 외국어 | [중국어로 배우는 일본어 3일 계획](../../examples/languages/zh-ja/plan.md) · [3일 차 독립 대화 과제](../../examples/languages/zh-ja/day03-task.md) · [영어로 배우는 독일어 첫 수업](../../examples/languages/en-de/day01.md) · [연습지](../../examples/languages/en-de/worksheet.md) |
| 학교·대학 | [중국어 교과서 수업 5편](../../examples/textbooks/README.md) · [여러 언어로 된 대학 수업](../../examples/university/README.md) · [하버드 CS50x 첫 수업(영어 PDF)](../../examples/university/cs50x-en/Day01.pdf) · [모든 예시](../../examples/README.md) |
| 그림으로 읽는 수업 · 중국어 | [예산에 맞는 항공권 고르기](../../examples/agent-product/pdf/Agent%E4%BA%A7%E5%93%81%E8%AE%BE%E8%AE%A1_%E6%AF%8F%E6%97%A5%E5%AD%A6%E4%B9%A0_Day01_%E4%BB%8E%E8%81%8A%E5%A4%A9%E5%9B%9E%E7%AD%94%E5%88%B0%E5%AE%8C%E6%88%90%E4%BB%BB%E5%8A%A1.pdf) · [에이전트의 피드백 경로 따라가기](../../examples/agent-product/pdf/Agent%E4%BA%A7%E5%93%81%E8%AE%BE%E8%AE%A1_%E6%AF%8F%E6%97%A5%E5%AD%A6%E4%B9%A0_Day02_%E5%B7%A5%E4%BD%9C%E6%B5%81%E4%B8%8EAgent%E5%A6%82%E4%BD%95%E9%80%89%E6%8B%A9.pdf) · [명나라 그림을 박물관 기록과 대조하기](../../examples/ming-history/pdf/%E6%98%8E%E6%9C%9D%E5%8E%86%E5%8F%B2_%E6%AF%8F%E6%97%A5%E5%AD%A6%E4%B9%A0_Day01_%E6%97%B6%E9%97%B4%E7%BA%BF%E4%B8%8E%E5%8F%B2%E6%96%99%E5%A6%82%E4%BD%95%E4%BD%BF%E7%94%A8.pdf) · [휴대전화 스캔 요청의 경로 추적하기](../../examples/technology/pdf/%E7%A7%91%E6%8A%80%E9%80%9A%E8%AF%86_%E6%AF%8F%E6%97%A5%E5%AD%A6%E4%B9%A0_Day01_%E4%BB%8E%E6%89%8B%E6%9C%BA%E7%9C%8B%E6%8A%80%E6%9C%AF%E7%B3%BB%E7%BB%9F.pdf) · [다음 자습에 참여하고 싶은 학생의 비율 비교하기](../../examples/university/positive-psychology-zh/Day01.pdf) |

<a href="../../examples/README.md"><img src="../../docs/assets/learning-sample-gallery.png" alt="학습 자료 25개를 모은 그림. 마지막 줄에는 외국어 학습 예시 5개가 있습니다." width="100%"></a>

<a id="versions"></a>
## 버전 안내

| 버전 | 학습에 주는 도움 |
| --- | --- |
| **[v5.3.0](#instant-learning)** | 한 번만 배울 때는 계획 승인이나 일정 예약이 필요 없습니다. 이어서 공부할 때는 이미 확인한 자료를 활용할 수 있습니다. |
| **[v5.2.0](#adaptive-learning)** | 며칠 뒤 같은 개념을 새로운 상황에서 복습하세요. 이전 답변을 바탕으로 다음 수업의 설명과 예시, 연습 문제를 조정합니다. |
| **[v5.1.0](#resume-learning)** | 저장한 위치에서 학습을 이어갑니다. 새 수업 자료에는 학습 목표와 관련 읽을거리를 제시하고, 연습 문제와 예시 답안을 구분합니다. 원하면 짧은 퀴즈도 요청할 수 있습니다. |
| **v5.0.0** | 모국어로 배우는 외국어 과정, 읽기 질문과 출처를 갖춘 그림, 135개의 학습 자료가 추가되었습니다. |
| **v4.0–4.2** | 교과서의 특정 연도 판본이나 최신판을 찾아 원본 그림과 함께 공부하고, 새 상황에 개념을 적용하는 문제를 풉니다. |
| **v3.0.0** | 대학 강좌 경로를 선택하고 자료 버전과 실제 다국어 문서를 확인합니다. |
| **v2.3–v2.6** | 짧은 확인 문제, 개인 자료 학습, 필요한 복습, 편리한 설치와 업데이트. |
| **v2** | 10개 언어, 로컬 형식 4종과 연결된 문서 서비스 저장. |
| **v1** | 개인 계획을 승인하고 삽화, 연습, 추가 읽기가 담긴 PDF로 학습. |

<a id="university-courses"></a>
## 내장 강좌와 학습 자료 찾기

제목, 주제 또는 제공 기관으로 찾을 수 있습니다. **“언어에 관한 TED 강연을 찾아 줘”** 또는 **“예일대학교 Modern Poetry 강좌로 학습 계획을 짜 줘”**라고 요청해 보세요. 책 한 장이나 강연 한 편만 골라 배울 수 있습니다. 전체 강좌를 원하면 학습 언어와 시간을 정하고 계획을 확인하세요.

제목을 누르면 원문이 열립니다. 출판사가 서지 정보만 공개한 책은 열람 권한이 있는 장으로 공부할 수 있습니다. [강좌 판본과 강사진](../course-catalog-sources.md) · [자료 이용 안내](../curated-learning-resources.md)

<!-- catalog:start -->

| 대학·기관·저자 | 강좌와 학습 자료 (135) |
| --- | --- |
| 칭화대학교 | **강좌** [中国建筑史——史前至两宋辽金](https://higher.smartedu.cn/course/687eb7bf16c43a09c0e58c23) · [文物精品与文化中国](https://higher.smartedu.cn/course/6a5e9b52b44e493c768f8c9c) · [中国建筑史（下）（自主模式）](https://v1-www.xuetangx.com/courses/course-v1%3ATsinghuaX%2B80000901X_2%2Bsp/about) · [艺术的启示](https://higher.smartedu.cn/course/6786ec4c225d72705e5dc29e) · [校园风物与大学文化——以清华大学为例](https://higher.smartedu.cn/course/6a5e9b60b44e493c768f8cba) · [数据结构(上)](https://www.xuetangx.com/course/THU08091000384/) · [大学历史与文化](https://next.xuetangx.com/course/THU04011000284/29592783)<br>**공개 참고 자료** [人工智能通识教育红皮书](https://aige.cs.tsinghua.edu.cn/redbook/) |
| 베이징대학교 | **강좌** [经典昆曲欣赏](https://www.icourse163.org/course/PKU-1470426173?tid=1474265476) · [人工智能与信息社会](https://www.icourse163.org/course/PKU-1003471009?tid=1476756462) · [西方音乐欣赏](https://www.icourse163.org/course/PKU-1207132813?tid=1207476216) · [人工智能原理](https://www.icourse163.org/course/PKU-1002188003?tid=1472399493) · [语言学概论](https://www.icourse163.org/course/PKU-1205727813) · [古代汉语](https://www.icourse163.org/course/PKU-1205726807) · [生理学（上）](https://www.icourse163.org/course/PKU-1205915814) |
| 푸단대학교 | **강좌** [人工智能，语言与伦理](https://www.icourse163.org/course/FUDAN-1205951803?tid=1475942449) · [比较文化研究](https://umoocs.unipus.cn/course/7944/tasks) · [深度学习及其应用](https://higher.smartedu.cn/course/622ac9f0bee70ef79f419877) · [中华优秀传统文化](https://higher.smartedu.cn/course/63ffd464af1f1b5d3ecfd579) · [政治学原理](https://www.icourse163.org/course/FUDAN-1461787179?tid=1462604462) · [古典诗词鉴赏](https://www.icourse163.org/course/FUDAN-1205950804) |
| 상하이교통대학교 | **강좌** [唐诗宋词人文解读](https://higher.smartedu.cn/course/69b0942995df98bb27ba19b4) · [数学的天空](https://higher.smartedu.cn/course/690530295345b68214577952) · [机器的征途：空天科技](https://higher.smartedu.cn/course/62354d7a9906eace0490b2aa) · [经济法](https://higher.smartedu.cn/course/67c2473d225d72705e7bb8c8) · [关爱生命——急救与自救技能](https://higher.smartedu.cn/course/69b0942695df98bb27ba19a1) · [建筑物理](https://www.icourse163.org/course/SJTU-1472028164) · [造型基础—设计素描](https://www.icourse163.org/course/SJTU-1206432804) · [设计创新的艺术](https://www.icourse163.org/course/SJTU-1207170808) |
| 저장대학교 | **강좌** [唐诗经典](https://higher.smartedu.cn/course/6982720195df98bb27cadb06) |
| 베이징사범대학교 | **강좌** [书法欣赏](https://www.icourse163.org/course/BNU-1003240002?tid=1488313456) |
| 하버드대학교 | **강좌** [Positive Psychology](https://ppc.sas.upenn.edu/sites/default/files/ppsyllabusschachar.pdf) · [CS50’s Introduction to Computer Science](https://cs50.harvard.edu/x/2026/syllabus/) · [Justice](https://sandel.scholars.harvard.edu/justice) · [Rhetoric: The Art of Persuasive Writing and Public Speaking](https://pll.harvard.edu/course/rhetoric-art-persuasive-writing-and-public-speaking) · [CS50’s Introduction to Artificial Intelligence with Python](https://cs50.harvard.edu/ai/) · [Masterpieces of World Literature](https://www.edx.org/learn/literature/harvard-university-masterpieces-of-world-literature) · [Pyramids of Giza: Ancient Egyptian Art and Archaeology](https://giza.fas.harvard.edu/videos/) |
| 예일대학교 | **강좌** [Introduction to Psychology](https://oyc.yale.edu/introduction-psychology/psyc-110) · [Financial Markets](https://oyc.yale.edu/economics/econ-252) · [Game Theory](https://oyc.yale.edu/economics/econ-159) · [Death](https://oyc.yale.edu/death/phil-176) · [Listening to Music](https://oyc.yale.edu/music/musi-112/lecture-1) · [Roman Architecture](https://oyc.yale.edu/history-of-art/hsar-252) · [Introduction to Theory of Literature](https://oyc.yale.edu/english/engl-300) · [The Atmosphere, the Ocean, and Environmental Change](https://oyc.yale.edu/geology-and-geophysics/gg-140) · [European Civilization, 1648-1945](https://oyc.yale.edu/history/hist-202) · [Philosophy and the Science of Human Nature](https://oyc.yale.edu/philosophy/phil-181) · [Principles of Evolution, Ecology and Behavior](https://oyc.yale.edu/ecology-and-evolutionary-biology/eeb-122) · [Introduction to Ancient Greek History](https://oyc.yale.edu/classics/clcv-205) · [The American Revolution](https://oyc.yale.edu/history/hist-116) · [Modern Poetry](https://oyc.yale.edu/english/engl-310) · [Capitalism: Success, Crisis, and Reform](https://oyc.yale.edu/political-science/plsc-270) · [Frontiers and Controversies in Astrophysics](https://oyc.yale.edu/astronomy/astr-160) · [Fundamentals of Physics I](https://oyc.yale.edu/physics/phys-200) · [Frontiers of Biomedical Engineering](https://oyc.yale.edu/biomedical-engineering/beng-100) · [The Psychology, Biology and Politics of Food](https://oyc.yale.edu/psychology/psyc-123) · [Milton](https://oyc.yale.edu/english/engl-220) |
| 매사추세츠 공과대학교 | **강좌** [Introduction to Computer Science and Programming in Python](https://ocw.mit.edu/courses/6-0001-introduction-to-computer-science-and-programming-in-python-fall-2016/video_galleries/lecture-videos/) · [Linear Algebra](https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/pages/calendar/) · [Classical Mechanics](https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/) · [Introduction to Art History](https://ocw.mit.edu/courses/4-601-introduction-to-art-history-fall-2018/pages/calendar/) · [Principles of Microeconomics](https://ocw.mit.edu/courses/14-01-principles-of-microeconomics-fall-2023/pages/calendar/) · [Art Since 1940](https://ocw.mit.edu/courses/4-651-art-since-1940-fall-2010/pages/lecture-notes/) · [Philosophy of Film](https://ocw.mit.edu/courses/24-213-philosophy-of-film-fall-2004/pages/calendar/) · [Introduction to Deep Learning](https://introtodeeplearning.com/2026/index.html) · [Introduction to Sustainable Energy](https://ocw.mit.edu/courses/22-081j-introduction-to-sustainable-energy-fall-2010/pages/calendar/)<br>**학술서 · MIT Press** [Deep Learning](https://www.deeplearningbook.org/) · [Probabilistic Machine Learning: An Introduction](https://probml.github.io/pml-book/book1.html) · [Reinforcement Learning: An Introduction](https://mitpress.mit.edu/9780262039246/reinforcement-learning/) |
| 스탠퍼드대학교 | **강좌** [Machine Learning](https://cs229.stanford.edu/syllabus-autumn2018.html) · [Deep Learning for Computer Vision](https://cs231n.stanford.edu/2026/schedule.html)<br>**학술서** [Speech and Language Processing](https://web.stanford.edu/~jurafsky/slp3/) · [Convex Optimization](https://web.stanford.edu/~boyd/cvxbook/) · [Introduction to Applied Linear Algebra – Vectors, Matrices, and Least Squares](https://web.stanford.edu/~boyd/vmls/)<br>**심층 해설 · Stanford Encyclopedia of Philosophy** [Aesthetic Judgment](https://plato.stanford.edu/entries/aesthetic-judgment/) · [Scientific Method](https://plato.stanford.edu/entries/scientific-method/) · [Personal Identity](https://plato.stanford.edu/entries/identity-personal/) · [Justice](https://plato.stanford.edu/entries/justice/) · [Chinese Ethics](https://plato.stanford.edu/entries/ethics-chinese/) · [The Philosophy of Music](https://plato.stanford.edu/entries/music/) |
| 헬싱키대학교 · MinnaLearn | **강좌** [Elements of AI: Introduction to AI](https://opin.fi/en/study-options/HY/elements-of-ai-introduction-to-ai/89eb0e79-873e-4d2a-aec5-d694d7762118) · [Elements of AI: Building AI](https://buildingai.elementsofai.com/) |
| OpenAI Academy | **강좌** [AI Foundations](https://academy.openai.com/public/courses/ai-foundations-dnq5w) · [Applied AI Foundations](https://academy.openai.com/public/courses/applied-ai-foundations-szsmv) · [Agents and Workflows](https://academy.openai.com/public/courses/agents-and-workflows-y0qoc) · [AI for College Students](https://academy.openai.com/public/courses/ai-for-college-students-gxgmr) |
| Anthropic · Claude Academy | **강좌** [AI Fluency: Framework and foundations](https://academy.claude.com/courses/ai-fluency-framework-foundations) · [AI Fluency for students](https://academy.claude.com/courses/ai-fluency-for-students) · [AI Fluency for educators](https://academy.claude.com/courses/ai-fluency-for-educators) |
| Hugging Face | **강좌** [AI Agents Course](https://huggingface.co/learn/agents-course/unit0/introduction) |
| 캘리포니아 대학교 버클리 | **강좌** [Introduction to Artificial Intelligence](https://inst.eecs.berkeley.edu/~cs188/sp26/) |
| DeepLearning.AI | **강좌** [AI For Everyone](https://www.coursera.org/learn/ai-for-everyone/) · [Generative AI for Everyone](https://www.coursera.org/learn/generative-ai-for-everyone/) |
| Microsoft | **강좌** [Generative AI for Beginners](https://github.com/microsoft/generative-ai-for-beginners/blob/79a4334e158147d4f36c27d805e0cb163c1e445b/README.md#-lessons) |
| Google | **강좌** [Google AI Essentials](https://grow.google/ai-essentials/) |
| Smarthistory | **공개 참고 자료** [Reframing Art History](https://smarthistory.org/reframing-art-history/) |
| 라이스대학교 · OpenStax | **교재** [Astronomy 2e](https://openstax.org/books/astronomy-2e/pages/preface) · [Biology 2e](https://openstax.org/books/biology-2e/pages/preface) · [Psychology 2e](https://openstax.org/books/psychology-2e/pages/preface) · [Introduction to Sociology 3e](https://openstax.org/books/introduction-sociology-3e/pages/preface) · [Principles of Economics 3e](https://openstax.org/books/principles-economics-3e/pages/preface) · [Chemistry 2e](https://openstax.org/books/chemistry-2e/pages/preface) · [University Physics Volume 1](https://openstax.org/books/university-physics-volume-1/pages/preface) · [Calculus Volume 1](https://openstax.org/books/calculus-volume-1/pages/preface) · [World History Volume 1, to 1500](https://openstax.org/books/world-history-volume-1/pages/preface) · [Introduction to Philosophy](https://openstax.org/books/introduction-philosophy/pages/preface) · [Introductory Statistics 2e](https://openstax.org/books/introductory-statistics-2e/pages/preface) · [Entrepreneurship](https://openstax.org/books/entrepreneurship/pages/preface) · [Business Ethics](https://openstax.org/books/business-ethics/pages/preface) |
| 《Dive into Deep Learning》 저자진 | **학술서** [动手学深度学习](https://zh.d2l.ai/) |
| O’Reilly | **학술서** [R for Data Science (2e)](https://r4ds.hadley.nz/) |
| Distill | **심층 해설** [Attention and Augmented Recurrent Neural Networks](https://distill.pub/2016/augmented-rnns/) · [How to Use t-SNE Effectively](https://distill.pub/2016/misread-tsne/) · [Feature Visualization](https://distill.pub/2017/feature-visualization/) · [Why Momentum Really Works](https://distill.pub/2017/momentum/) · [Deconvolution and Checkerboard Artifacts](https://distill.pub/2016/deconv-checkerboard/) · [A Gentle Introduction to Graph Neural Networks](https://distill.pub/2021/gnn-intro/) · [Computing Receptive Fields of Convolutional Neural Networks](https://distill.pub/2019/computing-receptive-fields/) · [A Visual Exploration of Gaussian Processes](https://distill.pub/2019/visual-exploration-gaussian-processes/) |
| 캘리포니아 공과대학교 | **연속 강연** [The Feynman Lectures on Physics, Volume I](https://www.feynmanlectures.caltech.edu/I_toc.html) · [The Feynman Lectures on Physics, Volume II](https://www.feynmanlectures.caltech.edu/II_toc.html) · [The Feynman Lectures on Physics, Volume III](https://www.feynmanlectures.caltech.edu/III_toc.html) |
| 영국 왕립연구소 | **연속 강연** [The truth about AI](https://www.rigb.org/christmas-lectures/watch-2023-christmas-lectures)<br>**강연** [Growing up in the universe – Waking up in the universe (1991)](https://www.rigb.org/explore-science/explore/video/growing-universe-waking-universe-1991) |
| TED | **강연** [How language shapes the way we think](https://www.ted.com/talks/lera_boroditsky_how_language_shapes_the_way_we_think) · [The danger of a single story](https://www.ted.com/talks/chimamanda_ngozi_adichie_the_danger_of_a_single_story) · [The best stats you’ve ever seen](https://www.ted.com/talks/hans_rosling_the_best_stats_you_ve_ever_seen) · [Do schools kill creativity?](https://www.ted.com/talks/sir_ken_robinson_do_schools_kill_creativity) · [The power of introverts](https://www.ted.com/talks/susan_cain_the_power_of_introverts) · [Inside the mind of a master procrastinator](https://www.ted.com/talks/tim_urban_inside_the_mind_of_a_master_procrastinator) · [10 ways to have a better conversation](https://www.ted.com/talks/celeste_headlee_10_ways_to_have_a_better_conversation) · [How to speak so that people want to listen](https://www.ted.com/talks/julian_treasure_how_to_speak_so_that_people_want_to_listen) · [The power of vulnerability](https://www.ted.com/talks/brene_brown_the_power_of_vulnerability) · [We should all be feminists](https://www.ted.com/talks/chimamanda_ngozi_adichie_we_should_all_be_feminists) |

<!-- catalog:end -->

하루 10분은 작은 학습 단계에 해당합니다. 원래 강의 한 회나 전체 과정을 10분에 마친다는 뜻이 아닙니다. 원래 학습량을 표시하고 긴 읽기, 문제 풀이, 프로젝트에는 별도 시간을 배정합니다. 자료와 공개 상태는 바뀔 수 있습니다. 공개 강좌 자료를 바탕으로 만든 독립 학습 경로이며 전체 강의 내용은 포함하지 않습니다. 대학의 공식 인증이나 수료증을 뜻하지 않습니다.

## 내 자료로 학습

PDF, TXT, Markdown, HTML, DOCX, EPUB, PPTX, SRT, VTT를 사용할 수 있습니다. 장, 쪽수, 타임스탬프와 외부 보충 자료 허용 여부를 선택하세요. 설명과 확인 문제는 선택한 원문 위치에 연결됩니다. 구형 DOC와 RTF는 먼저 신뢰할 수 있는 도구로 변환해야 합니다.

“경제학을 조금 알고 싶어요”처럼 막연해도 괜찮습니다. 에이전트가 몇 가지 방향을 제시하고 꼭 필요한 것만 묻습니다. 먼저 기회비용 하나만 배워 보세요.

<a id="choose-your-learning-language"></a>
## 학습 언어 선택

**English · 简体中文 · 日本語 · 한국어 · Español · Français · Deutsch · Português · Русский · العربية**

계획과 수업은 위 10개 언어를 지원합니다. 원자료나 이 페이지의 언어와 다르게 선택할 수 있습니다. 아랍어 문서는 오른쪽에서 왼쪽으로 표시됩니다.

<a id="output-destinations"></a>
## 강좌 저장 위치 선택

| 저장 위치 | 사용 방법 |
| --- | --- |
| PDF · HTML · DOCX · Markdown | 폴더와 PDF, HTML, DOCX 또는 Markdown을 선택합니다. HTML은 삽화를 하나의 오프라인 파일에 담고 외부 링크는 인터넷이 필요합니다. |
| Notion | 공식 `ntn` CLI로 상위 페이지를 연결합니다. |
| Obsidian | 기존 로컬 Vault와 강좌 폴더를 지정합니다. Obsidian API는 사용하지 않습니다. |
| Feishu / 飞书 | 공식 `lark` CLI와 사용자 인증으로 문서 폴더를 연결합니다. |
| DingTalk / 钉钉 | 공식 `dws` CLI로 폴더를 연결합니다. 조직 승인이 필요할 수 있습니다. |
| Tencent Docs / 腾讯文档 | 루트나 폴더를 고르고 공식 OAuth/MCP 인증을 진행합니다. |

저장할 곳을 알려 주면 기존 접근 권한을 확인하고 필요한 설정을 안내하며 이름을 붙인 연결을 재사용합니다. 비밀번호나 토큰을 채팅에 붙여 넣지 마세요.

<a id="quick-start"></a>
## 설치하고 시작하기

에이전트에게 최신 버전을 설치하고 현재 클라이언트가 스킬을 찾고 사용할 수 있는지 확인해 달라고 하세요. 업데이트 시 기존 강좌와 연결을 유지하세요. Node.js가 있다면 다음을 실행합니다.

```sh
npx skills@latest add ShawnRen57/omni-learning-anything --skill omni-learning-anything -g
```

Claude Code에서는 플러그인 설치기를 사용하세요.

```text
/plugin install omni-learning-anything --marketplace ShawnRen57/omni-learning-anything
```

Node.js가 없어도 위 ZIP을 클라이언트에 업로드하거나 에이전트에게 설치를 요청할 수 있습니다. `skills.sh`는 제공 중이고 SkillHub의 현재 등록 버전은 v2.6.0입니다. 채널별 버전은 배포 안내를 확인하세요.

<a id="instant-learning"></a>
## 궁금한 내용만 한 수업으로

> “중국 인민교육출판사 초등학교 3학년 수학 상권에 나온 그림으로 직사각형의 둘레를 구할 때 왜 2를 곱하는지 아이에게 설명해 주세요. 오늘은 이것만 배울게요.”

에이전트가 출처와 그림을 확인하고 설명에 필요한 정보만 묻습니다. 아이의 눈높이에 맞는 그림과 예제, 연습 문제가 담긴 자료를 바로 받습니다. 계획 승인이나 일정 예약은 필요 없습니다. 원할 때 짧은 퀴즈와 피드백을 요청하세요. 단순한 사실 질문에는 바로 답합니다.

“이제 이 단원 전체를 공부하고 싶어요.” 이미 확인한 교재와 학습 수준을 바탕으로 계획을 제안합니다. 전체 강좌는 학습자가 승인한 뒤 시작합니다.

## 전체 강좌 시작하기

```text
내장 강좌를 보여 줘. 하버드 CS50x 2026을 자료로 사용해 줘.
초보자에게 한국어로 하루 20분씩 가르쳐 줘.
원래 단원 순서와 학습량을 표시해 줘.
오프라인 HTML로 저장하고 먼저 계획을 보여 줘.
```

“이 EPUB의 첫 두 장을 15분씩 공부하게 해 줘” 또는 “예일 금융시장 2011 강좌로 금융기관을 이해하고 싶어”라고 해도 됩니다.

강좌 계획을 확인하고 승인한 뒤 첫 수업을 요청하세요. 에이전트가 예약을 지원한다면 시각과 시간대를 정하세요. 예약 시각에 자료 준비를 시작하고 조사와 검토를 마친 뒤 전달합니다.

<a id="resume-learning"></a>
## 이어서 학습하기

- **공부를 마칠 때** “2과의 흐름도까지 읽었어. 화살표가 왜 되돌아가는지 아직 모르겠어. 여기까지 기록해 줘.”
- **다시 시작할 때** “오늘은 5분밖에 없어. 지난번에 멈춘 곳부터 이어서 하자.”

새 대화에서도 에이전트가 같은 강좌 폴더에 접근할 수 있으면 원래 자료를 열고 남은 시간에 맞춰 다음 단계를 제안합니다. 저장한 위치는 언제든 수정하거나 미해결 질문과 함께 지울 수 있습니다. 매일 진도를 보고할 필요는 없으며 수업 자료는 정해진 일정에 따라 도착합니다.

<a id="adaptive-learning"></a>
## 내 답에 맞춰 달라지는 수업

도우미가 항공권 예약을 마쳤다고 답했지만 항공사에는 예약 기록이 없습니다. 반면 호텔 예약을 취소해 달라는 요청에는 답이 없었지만 호텔 시스템에는 **취소 완료**라고 나옵니다. 어느 요청이 처리됐을까요? 어떤 기록을 보고 판단했나요?

틀렸다면 다음 수업에서 중요한 조건 하나만 다른 두 사례를 비교해 볼 수 있습니다. 힌트를 보고 맞혔다면 다음에는 힌트를 줄입니다. 여러 상황에서 혼자 답을 찾았다면 반복 설명을 줄입니다. 답변 기록이 없으면 원래 계획대로 진행합니다.

- “어제 배운 개념을 다른 상황에 적용해 볼래. 처음에는 힌트 없이 한 문제만 내 줘.”
- “지난번 문제를 그대로 다시 풀어 볼래.”
- “내가 뭐라고 답해서 이 예시를 고른 거야? 지난번 채점도 다시 확인해 줘.”

복습은 요청할 때 시작합니다. 새 문제는 원래 교재의 범위 안에서 출제하고 학습 목표와 시간은 유지합니다. 채점 근거를 확인하고 정정을 요청할 수 있습니다. 숙달도를 퍼센트로 매기지 않습니다.

## 확인 문제, 피드백과 복습

원할 때 카드나 텍스트로 짧은 문제 1~3개를 요청하세요. 자료에 근거한 피드백과 힌트를 받고, 요청하면 긴 시험도 가능합니다. 학습 기록은 백그라운드에서 갱신되어 읽는 흐름을 방해하지 않습니다.

“오늘 뭘 복습할까?”라고 물으면 기존 시간 안에서 짧은 복습을 제안합니다. “이번 주 답변으로 무엇을 알 수 있어?”라고 물으면 근거와 함께 돌아봅니다. 판단을 수정하거나 주제를 제외하거나 새 수업을 우선할 수 있습니다. 별도의 자동 시험이나 타이머를 만들지 않습니다.

수업 목표, 범위, 일정은 동의한 뒤에만 변경합니다. 기존 계획과 이력은 남습니다. 원하면 Anki용 CSV로 내보낼 수 있으며 자동 동기화는 지원하지 않습니다.

[WorkBuddy 확인 문제, 피드백 및 계획 조정 데모](../../README.md#workbuddy-demo)

## 사용 안내와 실행 조건

[설치와 업데이트](../../skills/omni-learning-anything/references/install.md) · [형식과 글꼴](../../skills/omni-learning-anything/references/setup.md) · [문서 연결](../../skills/omni-learning-anything/references/onboarding.md) · [배포 채널 상태](../../docs/distribution-channels.md) · [v3.0.0 검증 기록](../../docs/release-validation-v3.0.0.md)

호스트의 조사, 문서 작성, 예약 도구를 쓰는 Agent Skill입니다. PDF만 XeLaTeX가 필요합니다. 클라우드 접근, 기기 간 동기화, 무인 전달은 호스트, 계정, 권한에 따라 달라집니다. 현재 클라이언트의 기능을 확인하며 모든 플랫폼 지원을 전제하지 않습니다.

[MIT](../../LICENSE) · [Changelog](../../CHANGELOG.md) · [Attribution](../../ATTRIBUTION.md)
