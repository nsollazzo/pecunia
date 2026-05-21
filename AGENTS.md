# AGENTS.md — pecunia CLI

Machine-oriented spec for AI agents driving this CLI.

## Summary

`pecunia` is a finance/quant formula CLI. Commands are pure functions over
`decimal.Decimal` values.

## Invocation — always pass `--format json` (or `-f json`)

```
pecunia <category> <command> [--<arg> <value>]... --format json
```

Categories ship today: `valuation`, `cash-flow`. Discover the full set with
`pecunia schema`.

## Discovery — one call, full machine schema

```
pecunia schema
```

Returns:

```json
{
  "schema_version": "1",
  "name": "pecunia",
  "version": "<semver>",
  "commands": [
    {
      "path": ["valuation", "ev"],
      "summary": "Enterprise Value = …",
      "parameters": [
        {"name": "market_cap", "type": "Decimal", "required": true,  "default": null},
        {"name": "minority_interest", "type": "Decimal", "required": false, "default": "0"}
      ]
    }
  ]
}
```

CLI parameter names map to flags by `snake_case` → `--kebab-case`
(`market_cap` → `--market-cap`).

## Success envelope (stdout)

```json
{
  "schema_version": "1",
  "command": "valuation.ev",
  "formula": "Enterprise Value",
  "result": { "value": "650", "type": "decimal" },
  "inputs": {
    "market_cap": "500",
    "total_debt": "200",
    "cash": "50",
    "minority_interest": "0",
    "preferred_equity": "0"
  }
}
```

Numbers are JSON strings to preserve decimal precision. Parse as `Decimal`,
not `float`.

## Error envelope (stderr, only when `--format json`)

```json
{
  "schema_version": "1",
  "error_code": "usage_error" | "internal_error",
  "command": "valuation.ev",
  "message": "<human text>",
  "retryable": false,
  "recovery_actions": ["pecunia schema --json", "pecunia --help"]
}
```

## Exit codes

| Code | Meaning           | Retry? |
| ---- | ----------------- | ------ |
| 0    | Success           | —      |
| 2    | Usage / validation | No — fix the inputs |
| 1    | Internal error    | No — file an issue |

## Determinism guarantees

- Formulas are pure functions: same inputs → same output, no IO.
- All math uses `decimal.Decimal`. No FP rounding surprises.
- The JSON `schema_version` will bump on any breaking change.

## Adding a new formula (3 steps)

1. Pure function in `src/pecunia/formulas/<category>.py` taking and returning
   `Decimal`. Add it to `__all__`.
2. Cyclopts command in `src/pecunia/cli.py` under the matching sub-app;
   forward inputs to `render_result(command="…", label="…", value=…, inputs={…}, fmt=fmt)`.
3. Tests in `tests/formulas/test_<category>.py`: at least one textbook
   example plus one Hypothesis property test for an invariant. Formulas
   must stay at 100% coverage (enforced in CI).
