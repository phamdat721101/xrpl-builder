HOOKS_CODING_RULES = {
    "name": "XRPL Hooks Coding Rules",
    "description": "Guidelines for XRPL Hooks development in C",
    "language": "C",
    "required_functions": {
        "hook": "int64_t hook(uint32_t reserved) — main entry point, called on transaction",
        "cbak": "int64_t cbak(uint32_t reserved) — callback for emitted transaction results",
    },
    "patterns": {
        "accept": 'accept(SBUF("message"), 0);',
        "rollback": 'rollback(SBUF("error"), 0);',
        "emit": "emit(tx_blob, tx_len, emithash);",
    },
    "state_management": {
        "set": "state_set(value, value_len, key, 32);",
        "get": "state(value, value_len, key, 32);",
        "foreign": "state_foreign(value, value_len, key, 32, namespace, 32, account, 20);",
    },
    "limits": {
        "max_instructions": 65536,
        "max_state_entries": 256,
        "max_emit": 256,
        "max_hook_data_size": 256,
    },
    "builder": {"url": "https://hooks-builder.xrpl.org", "description": "Web IDE for Hooks development"},
    "header": '#include "hookapi.h"',
}
