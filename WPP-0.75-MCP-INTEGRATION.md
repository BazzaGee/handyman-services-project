# Phase 0.75: MCP Integration - Quick Reference

**Status:** ✅ IMPLEMENTED AND READY  
**Version:** 1.0  
**Last Updated:** March 26, 2026

---

## Overview

Phase 0.75 installs and configures the **Abilities API + MCP Adapter** for WordPress, enabling OpenCode to communicate with WordPress via the MCP (Model Context Protocol).

### What It Does

1. ✅ Installs Abilities API plugin from GitHub
2. ✅ Installs MCP Adapter plugin from GitHub
3. ✅ Applies critical bug fixes automatically
4. ✅ Creates Application Password for authentication
5. ✅ Updates opencode.json with MCP configuration
6. ✅ Runs 8 comprehensive tests to verify everything works

---

## Usage

### Option 1: As Part of Workflow

```bash
/wpp-wordpress-populate --resume
```

This will automatically run Phase 0.75 after Phase 0.5 (Docker Initiate).

### Option 2: Standalone Execution

```bash
python ~/.config/opencode/scripts/wpp-0.75-mcp-install.py
```

### Option 3: Specific Phase

```bash
/wpp-wordpress-populate --phase=0.75
```

---

## Prerequisites

- ✅ WordPress instance must be running (from Phase 0.5)
- ✅ `.wp-instance.json` must exist in project directory
- ✅ Docker must be running
- ✅ WP-CLI must be available in WordPress container

---

## What Gets Installed

### Plugins

| Plugin | Source | Purpose |
|--------|--------|---------|
| **Abilities API** | [GitHub](https://github.com/WordPress/abilities-api) | Framework for registering WordPress capabilities |
| **MCP Adapter** | [GitHub](https://github.com/WordPress/mcp-adapter) | Converts abilities to MCP tools |

### Bug Fixes Applied

1. **ExecuteAbilityAbility.php** - Fixes empty array → null conversion bug
2. **REST API Schema** - Adds MCP metadata to schema

### Configuration

Updates `~/.config/opencode/opencode.json` with:

```json
{
  "mcp": {
    "wordpress": {
      "type": "local",
      "command": ["npx", "-y", "@automattic/mcp-wordpress-remote@latest"],
      "environment": {
        "WP_API_URL": "http://localhost:8080/wp-json/mcp/mcp-adapter-default-server",
        "WP_API_USERNAME": "Barry",
        "WP_API_PASSWORD": "generated-password"
      },
      "enabled": true,
      "timeout": 60000
    }
  }
}
```

---

## Test Suite

Phase 0.75 runs 8 comprehensive tests:

1. ✅ Plugin Installation Verification
2. ✅ MCP Endpoint Accessibility
3. ✅ MCP Session Initialization
4. ✅ Ability Discovery
5. ✅ core/get-site-info Execution
6. ✅ core/get-user-info Execution
7. ✅ core/get-environment-info Execution
8. ✅ Error Handling

**All tests must pass for successful installation.**

---

## Output

### Success Message

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Phase 0.75: MCP Integration Complete
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✓ ALL TESTS PASSED

Plugins Installed:
  ✓ Abilities API (active)
  ✓ MCP Adapter (active)

Bug Fixes Applied:
  ✓ ExecuteAbilityAbility.php (empty array → null bug)
  ✓ REST API schema (mcp metadata exposure)

Authentication:
  ✓ Application Password created for: Barry
  ✓ Password: abcd-efgh-ijkl-mnop

Configuration:
  ✓ opencode.json updated
  ✓ MCP endpoint: http://localhost:8080/wp-json/mcp/mcp-adapter-default-server

Test Results: 8/8 PASSED

Installation log: logs/wpp-mcp-install.log

Status: READY FOR USE
```

### Log Files

- **Installation Log:** `logs/wpp-mcp-install.log`
- **Workflow Log:** `~/.config/opencode/logs/wpp-workflow.log`

---

## Troubleshooting

If Phase 0.75 fails:

1. **Check the log:** `cat logs/wpp-mcp-install.log`
2. **Read the guide:** `~/.config/opencode/docs/mcp-adapter-troubleshooting-guide.md`
3. **Verify Docker:** `docker ps`
4. **Check WordPress:** Visit `http://localhost:<port>/wp-admin`

### Common Issues

| Issue | Solution |
|-------|----------|
| Docker not running | Start Docker Desktop |
| WordPress not accessible | Run Phase 0.5 first |
| GitHub download fails | Check internet connection, script will retry |
| Application password fails | Verify user exists in WordPress |

---

## File Locations

| File | Location |
|------|----------|
| **Installation Script** | `~/.config/opencode/scripts/wpp-0.75-mcp-install.py` |
| **Troubleshooting Guide** | `~/.config/opencode/docs/mcp-adapter-troubleshooting-guide.md` |
| **Installation Log** | `logs/wpp-mcp-install.log` |
| **OpenCode Config** | `~/.config/opencode/opencode.json` |
| **Instance Config** | `.wp-instance.json` |

---

## Next Steps

After Phase 0.75 completes successfully:

1. **Continue to Phase 1.0:**
   ```bash
   /wpp-wordpress-populate --resume
   ```

2. **Or start Business Research:**
   ```bash
   /wpp-1.0-business-researcher
   ```

3. **Verify MCP is working:**
   ```bash
   curl -u <user>:<password> \
     http://localhost:<port>/wp-json/mcp/mcp-adapter-default-server
   ```

---

## Architecture

```
OpenCode (AI Agent)
    ↓
@automattic/mcp-wordpress-remote (MCP Proxy)
    ↓
WordPress MCP Endpoint (/wp-json/mcp/mcp-adapter-default-server)
    ↓
MCP Adapter Plugin
    ↓
Abilities API Plugin
    ↓
WordPress Core Functions
```

---

## Related Documentation

- [Complete Troubleshooting Guide](~/.config/opencode/docs/mcp-adapter-troubleshooting-guide.md)
- [MCP Adapter GitHub](https://github.com/WordPress/mcp-adapter)
- [Abilities API GitHub](https://github.com/WordPress/abilities-api)
- [MCP Specification](https://modelcontextprotocol.io)

---

**Phase:** 0.75 - MCP Integration  
**Status:** ✅ Production Ready  
**Dependencies:** Phase 0.5 (Docker Initiate)  
**Next Phase:** Phase 1.0 (Business Research)
