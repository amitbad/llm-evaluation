# M10-T04 - MCP Evaluation and Testing

This packet is an offline teaching lab. It implements a small deterministic
mock MCP-shaped client/server contract with standard-library Python. It is not
an MCP SDK and it is not a full protocol conformance suite.

## Run the verified offline lab

From the repository root:

```bash
python3 phase-5-production-eval/mcp-evaluation/mcp_lab.py
python3 -m unittest discover \
  -s phase-5-production-eval/mcp-evaluation \
  -p 'test_*.py'
```

The runner reads `mcp_cases.json` and writes:

- `results/mcp_evaluation_results.json`
- `results/mcp_evaluation_report.html`
- `results/mcp_terminal_output.txt`

The independent exercise uses `independent_cases.json`:

```bash
python3 phase-5-production-eval/mcp-evaluation/mcp_lab.py \
  --cases phase-5-production-eval/mcp-evaluation/independent_cases.json \
  --json-out /tmp/mcp-independent.json \
  --html-out /tmp/mcp-independent.html \
  --terminal-out /tmp/mcp-independent.txt
```

## Contract boundary

The fixture declares MCP protocol version `2025-06-18`, matching the versioned
MCP specification URL used in the lesson:
<https://modelcontextprotocol.io/specification/2025-06-18>.
The mock covers JSON-RPC-shaped initialization, tool discovery, input schemas,
structured results, errors, permissions and bounded retry behavior. It includes
resources and prompts in discovery metadata but does not implement their full
protocol operations.

The lab deliberately separates:

- `PASS`: expected behavior was observed.
- `FAIL`: a deterministic quality, schema, permission or agent assertion failed.
- `ERROR`: infrastructure/protocol execution could not produce usable evidence.
- `SKIPPED`: a planned case was not eligible.

Infrastructure errors never become ordinary quality failures. Protocol behavior,
tool correctness, agent reasoning and release-blocking status stay distinct in
the JSON and HTML reports.

## Optional real MCP extension

`requirements-real-mcp.txt` records a documented target of `mcp==1.9.4`. The
current environment has `mcp==1.28.0`, which is intentionally not treated as
the pinned target. Neither version was used for an SDK client/server exchange,
so this is not a tested SDK integration and no interoperability claim is made.

For an approved local-only experiment, create an isolated environment, install
the pinned package, and run a local server/client pair using only the fictional
fixtures. Keep credentials outside source files:

```bash
python3.11 -m venv .venv-mcp
.venv-mcp/bin/python -m pip install -r phase-5-production-eval/mcp-evaluation/requirements-real-mcp.txt
.venv-mcp/bin/python -m pip check
```

Before interpreting any result, confirm the installed SDK's protocol version,
transport, capability negotiation and error semantics against the current
official specification. The offline packet remains the reproducible core.
