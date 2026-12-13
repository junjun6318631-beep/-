# hiermodel: 계층 분할 멀티에이전트 3D 모델링 (Claude Code 플러그인)

모델을 구역(zone)으로 나누고, 복잡한 구역은 하위 구역으로 다시 나눈 뒤, 말단 구역마다
**별도 서브에이전트(hm-zone-builder)** 가 Blender 파이썬 코드로 만들게 하는 플러그인입니다.
오케스트레이터(메인 Claude)는 설계 명세, 구역 간 계약, 조립과 검수를 맡습니다.
기본 목표는 **1000~2000 파츠**, 말단 구역 하나에 40~200 파츠입니다.

![example](skills/hier-model/examples/example_bot/preview.png)

(위 이미지는 동봉된 예제 `example_bot`: 6개 구역 + 좌우 미러 2개, 725 파츠. 몸통은 디테일 가이드를 적용한 버전.)

## 구성

```
hiermodel-plugin/
├─ .claude-plugin/plugin.json
├─ agents/hm-zone-builder.md        구역 하나를 만드는 서브에이전트 (기본 sonnet)
└─ skills/hier-model/
   ├─ SKILL.md                      오케스트레이터 작업 순서 (/hier-model)
   ├─ references/api.md             구역 코드 API (ctx, detail 헬퍼)
   ├─ references/spec.md            model.json 형식과 분할 요령
   ├─ references/detailing.md       디테일 가이드: 유명 모델 33개에서 뽑은 12개 규칙 + 체크리스트
   ├─ scripts/hm.py                 CLI (일반 파이썬, Blender를 띄움)
   ├─ scripts/hm_runner.py          Blender 내부 실행기
   ├─ scripts/hmlib/                ctx / detail / shapes / render / spec
   └─ examples/example_bot/         완성 예제
```

## 동작 방식

1. **명세(model.json)**: 전체 경계, 파츠 목표, 팔레트와 디자인 언어, 구역 트리를 적습니다.
   각 구역에는 경계 상자(bbox), 파츠 예산, 설명(brief), 연결점(anchor)이 있습니다.
   - `parent`로 하위 구역을 만듭니다 (팔 → 상완 / 전완). 서브에이전트는 다시 서브에이전트를
     띄울 수 없어서, "더 나누기"는 명세 단계에서 합니다. 빌더가 너무 크다고 판단하면
     SPLIT REQUEST로 분할안을 돌려보내고, 오케스트레이터가 명세를 고쳐 다시 배분합니다.
   - `mirror_of`로 좌우 대칭 구역은 자동 생성합니다 (에이전트 수 절반, 대칭 보장).
2. **배분**: `hm.py tasks --json`이 구역별 계약을 뽑고, 구역마다 서브에이전트를 병렬로 띄웁니다.
3. **구역 빌드**: 각 에이전트는 `zones/<구역>.py`의 `build(ctx)`만 작성합니다.
   `hm.py build --render`가 파츠 수, bbox 이탈 파츠, 3면 렌더(정면/측면/사선, 자홍색 = bbox와
   연결점)를 돌려주고, 렌더 확인은 최대 3번입니다.
4. **조립/검수/내보내기**: `hm.py assemble --render --export glb,blend`.

파츠 수는 손으로 하나씩 찍지 않고 `panelize`(패널 분할), `bolts`, `vent`, `greebles`, `pipe`,
`piston`, `radial_array`, `helix` 같은 디테일 헬퍼로 늘립니다. 코드 몇 줄로 수십 파츠가 나옵니다.

## 디테일 가이드 (references/detailing.md)

영화 VFX 로봇(트랜스포머, 퍼시픽 림), 스튜디오 미니어처(밀레니엄 팔콘, 스타 디스트로이어,
데스 스타, 엔터프라이즈 등), 메카 디자인(건담·건프라, 에반게리온, ED-209, 메탈기어 등),
CG 테스트 모델(유타 티포트, 스탠퍼드 버니 등) 33개의 위키백과 자료에서 뽑은 12개 규칙입니다.
특정 디자인을 베끼는 게 아니라 기법만 가져옵니다.

1. 크기 위계: 큰 파츠 3~12%, 중간 20~40%, 작은 파츠 50~75%
2. 단순한 형태부터, 디테일은 나중에
3. 디테일은 기능이 있어 보이게 (무작위 잡디테일보다 부품처럼 보이는 묶음)
4. 작은 반복 디테일이 크기감을 만든다 (사다리, 해치, 표시등, 경고 줄무늬)
5. 프레임 위에 장갑 (건프라 body on frame)
6. 큰 면은 패널로 나눈다
7. 쉬는 면을 남긴다 (바쁜 곳과 조용한 곳의 대비)
8. 실제 사물 부품을 어휘로 (트럭·건설장비·탱크 부품)
9. 관절에는 작은 파츠가 많이 ("손목 하나에 보이는 파츠 17개")
10. 얼굴과 초점 부위에 파츠를 몰아준다
11. 카메라가 보는 쪽에 디테일 (앞 50%, 옆 30%, 뒤 20%)
12. 하나의 강한 형태 모티프 + 동물·공학 논리

이를 위한 헬퍼 13개(`chamfer_plate`, `layered_plates`, `hazard_stripes`, `hatch`, `honeycomb`,
`trench`, `antenna`, `truss`, `ladder`, `tank`, `wheel`, `indicator_row`, `kitbash`)가 추가됐고,
빌드 리포트가 크기 등급 비율과 "맨살로 남은 큰 파츠"를 알려줘서 어디에 디테일이 부족한지 바로 보입니다.

## 설치

### 1. Blender

다음 중 하나:
- Blender 4.2 이상 설치 후 `blender`가 PATH에 있거나 `HM_BLENDER=/경로/blender` 설정
  (Windows 예: `HM_BLENDER="C:\Program Files\Blender Foundation\Blender 4.5\blender.exe"`)
- `pip install bpy` (bpy 5.x는 Python 3.13 전용) 후 `HM_PYTHON=/그/파이썬` 설정
- 헤드리스 리눅스 렌더에는 `apt-get install -y libegl1 libgl1`이 필요합니다.

확인:

```bash
python3 hiermodel-plugin/skills/hier-model/scripts/hm.py doctor
```

### 2. 플러그인

Claude Code에서:

```
/plugin marketplace add junjun6318631-beep/-
/plugin install hiermodel@junjun-plugins
```

플러그인 없이 스킬만 쓰려면 `skills/hier-model`을 `~/.claude/skills/`에,
`agents/hm-zone-builder.md`를 `~/.claude/agents/`에 복사하면 됩니다.

## 사용

Claude Code에 그냥 요청하면 됩니다:

> 드릴 팔이 달린 2m짜리 빨간 채굴용 메카를 1500파츠로 만들어줘

또는 `/hier-model`로 직접 호출합니다. CLI를 손으로 써볼 수도 있어요:

```bash
H=hiermodel-plugin/skills/hier-model/scripts/hm.py
python3 $H init mymodel --example
python3 $H validate mymodel
python3 $H tree mymodel
python3 $H new-zone mymodel torso        # zones/torso.py 뼈대 + 계약 주석
python3 $H build mymodel torso --render
python3 $H assemble mymodel --render --export glb,blend
```

## 비용 감각

- 실측: 구역 빌드 1회 1~3초, 600파츠 조립+렌더+내보내기 약 6초 (Blender 쪽 시간은 거의 무시 가능).
- 토큰은 에이전트 반복 횟수에서 나옵니다. 큰 모델 전에 구역 하나로 파일럿을 돌려
  `/cost`로 사용량을 보고 구역 수를 곱해 예상하세요.
- 서브에이전트는 sonnet, 렌더 검수는 구역당 3회 이하, 렌더는 한 장짜리 컨택트 시트입니다.
