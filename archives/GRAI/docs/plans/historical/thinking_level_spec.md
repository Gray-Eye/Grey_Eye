Now I have enough information. Let me create the specification document and implement the slash command.
# Wrote .opencode\thinking-level-spec.md
# Thinking Level Specification for DeepSeek V4 Flash (OpenCode Provider)

## Model
- **Provider**: `opencode` (built-in)
- **Model ID**: `deepseek-v4-flash-free`
- **Full Reference**: `opencode/deepseek-v4-flash-free`

## Supported Thinking Parameters

### 1. `reasoning_effort` (Primary Control)
DeepSeek V4 Flash supports the `reasoning_effort` parameter with these values:
| Value | Maps To | Description |
|-------|---------|-------------|
| `none` | `thinking: {type: "disabled"}` | Disable thinking entirely (fastest, cheapest) |
| `low` | `high` | Mapped to high (compatibility) |
| `medium` | `high` | Mapped to high (compatibility) |
| `high` | `high` | Standard thinking effort (default) |
| `max` | `max` | Maximum thinking effort |
| `xhigh` | `max` | Mapped to max (compatibility) |

**API Requirement**: When using `reasoning_effort`, must also pass `thinking: {type: "enabled"}` in the request body (OpenAI-compatible format) or use Anthropic-compatible API with `thinking` config.

### 2. `thinking` (Toggle)
```json
// Enable thinking (default for V4)
{"thinking": {"type": "enabled"}}

// Disable thinking
{"thinking": {"type": "disabled"}}
```

**Note**: Cannot specify both `thinking` and `reasoning_effort` in the same request when using some providers. OpenCode's DeepSeek V4 models use native `reasoning_effort` path.

## OpenCode Configuration

### Provider Configuration with Variants
Add to `opencode.json` under `provider.opencode.models`:

```json
{
  "provider": {
    "opencode": {
      "models": {
        "deepseek-v4-flash-free": {
          "variants": {
            "none": {
              "reasoningEffort": "none",
              "description": "No thinking - fastest, cheapest"
            },
            "low": {
              "reasoningEffort": "low",
              "description": "Low thinking effort (maps to high)"
            },
            "medium": {
              "reasoningEffort": "medium",
              "description": "Medium thinking effort (maps to high)"
            },
            "high": {
              "reasoningEffort": "high",
              "description": "High thinking effort (default)"
            },
            "max": {
              "reasoningEffort": "max",
              "description": "Maximum thinking effort"
            }
          }
        }
      }
    }
  }
}
```

### Agent-Level Configuration (Alternative)
Set default variant per agent in `agent.<name>`:
```json
{
  "agent": {
    "build": {
      "model": "opencode/deepseek-v4-flash-free",
      "variant": "high"
    }
  }
}
```

## Runtime Switching Methods

### Method 1: TUI Variant Selector (Built-in)
- Keybind: `Ctrl+T` (default `variant_cycle`)
- Cycles through configured variants
- Shows current variant in status bar

### Method 2: CLI `--variant` Flag
```bash
opencode run --variant=high "your prompt"
```

### Method 3: Custom Slash Command (This Implementation)
Create `/think` command to switch variants mid-session:
```bash
/think low     # Switch to low variant
/think medium  # Switch to medium variant
/think high    # Switch to high variant
/think max     # Switch to max variant
/think none    # Disable thinking
/think         # Show current variant
```

## Implementation Plan

### Step 1: Add Variants to Provider Config
Update `opencode.json` with provider.opencode.models.deepseek-v4-flash-free.variants

### Step 2: Create `/think` Slash Command
Add command to `command` section that:
1. Accepts argument: `none`, `low`, `medium`, `high`, `max`
2. Updates session variant (persists for session)
3. Prints confirmation

### Step 3: Command Template
The command should use a template that instructs the agent to acknowledge the variant change and confirm the new thinking level.

## Expected Behavior

| Command | Variant Set | Reasoning Effort | Thinking |
|---------|-------------|------------------|----------|
| `/think none` | `none` | `none` | Disabled |
| `/think low` | `low` | `low` → `high` | Enabled |
| `/think medium` | `medium` | `medium` → `high` | Enabled |
| `/think high` | `high` | `high` | Enabled |
| `/think max` | `max` | `max` | Enabled |
| `/think` | (show current) | - | - |

## Verification
After implementation:
1. Run `/think high` → should confirm "Thinking level set to: high"
2. Run `/think max` → should confirm "Thinking level set: max"
3. Run `/think none` → should confirm "Thinking disabled"
4. Run `/think` → should show current level