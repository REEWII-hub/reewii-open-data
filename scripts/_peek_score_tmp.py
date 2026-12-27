# -*- coding: utf-8 -*-
import io, json, os
ROOT=r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
score=json.load(io.open(os.path.join(ROOT,"dist","collection_ai_score.json"),encoding="utf-8"))
state=json.load(io.open(os.path.join(ROOT,"dist","answer_block_state_2026-12-20.json"),encoding="utf-8"))
print(type(score), len(score))
items = score.items() if isinstance(score,dict) else [(str(i),v) for i,v in enumerate(score)]
k0=list(items)[0]; print(k0)
print(type(state), (list(state)[:3] if not isinstance(state,dict) else list(state.items())[:2]))
