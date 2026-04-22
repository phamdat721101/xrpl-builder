"""XRPL Hooks templates with real C code."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class HooksTemplate:
    name: str
    description: str
    hook_type: str
    files: Dict[str, str]
    keywords: List[str]


BASIC_HOOK_TEMPLATE = HooksTemplate(
    name="Basic Hook",
    description="Simple hook that logs transaction details",
    hook_type="basic",
    keywords=["hook", "basic", "simple", "log"],
    files={
        "hook.c": '''#include "hookapi.h"

int64_t hook(uint32_t reserved) {
    TRACESTR("BasicHook: called.");

    uint8_t account[20];
    otxn_field(SBUF(account), sfAccount);

    uint8_t hash[32];
    otxn_id(SBUF(hash), 0);

    int64_t amount = otxn_field(0, 0, sfAmount);

    TRACEVAR(amount);
    TRACEHEX(hash);

    accept(SBUF("BasicHook: tx logged."), 0);
    _g(1, 1);
    return 0;
}

int64_t cbak(uint32_t reserved) {
    return 0;
}
''',
    },
)

FILTER_HOOK_TEMPLATE = HooksTemplate(
    name="Filter Hook",
    description="Hook that filters transactions by amount threshold",
    hook_type="filter",
    keywords=["filter", "guard", "threshold", "limit"],
    files={
        "hook.c": '''#include "hookapi.h"

#define THRESHOLD 1000000  // 1 XRP in drops

int64_t hook(uint32_t reserved) {
    TRACESTR("FilterHook: called.");

    uint8_t amount_buf[48];
    int64_t amount_len = otxn_field(SBUF(amount_buf), sfAmount);

    if (amount_len == 8) {
        int64_t drops = AMOUNT_TO_DROPS(amount_buf);
        TRACEVAR(drops);

        if (drops > THRESHOLD) {
            rollback(SBUF("FilterHook: amount exceeds threshold."), 1);
        }
    }

    accept(SBUF("FilterHook: tx allowed."), 0);
    _g(1, 1);
    return 0;
}

int64_t cbak(uint32_t reserved) {
    return 0;
}
''',
    },
)

HOOKS_TEMPLATES = {
    "basic": BASIC_HOOK_TEMPLATE,
    "filter": FILTER_HOOK_TEMPLATE,
}


def select_hooks_template(prompt: str) -> HooksTemplate:
    lower = prompt.lower()
    for t in HOOKS_TEMPLATES.values():
        if any(kw in lower for kw in t.keywords):
            return t
    return BASIC_HOOK_TEMPLATE


def get_hooks_template(hook_type: str) -> Optional[HooksTemplate]:
    return HOOKS_TEMPLATES.get(hook_type)


def list_hooks_templates() -> List[HooksTemplate]:
    return list(HOOKS_TEMPLATES.values())
