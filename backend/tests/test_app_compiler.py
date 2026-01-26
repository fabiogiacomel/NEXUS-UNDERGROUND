import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from backend.nexus.core.apps.compiler import CompilerApp

@pytest.mark.asyncio
async def test_compiler_glitch_injection(mock_operative):
    # Setup
    app = CompilerApp()
    session_state = mock_operative.current_task_state
    
    # Force Ep2 Mission State
    session_state["active_mission"] = "ep2_cemetery"
    
    # Buffer code
    app.code_buffer = ["#include <stdio.h>", "void main() {}"]
    
    # Mock Network Response
    mock_resp_obj = MagicMock()
    mock_resp_obj.status = 200
    mock_resp_obj.json = AsyncMock(return_value={
        "exit_code": 0,
        "output": "Hello Test",
        "error": ""
    })

    # Mock Context Managers for aiohttp
    # 1. atomic 'post' context
    mock_post_ctx = MagicMock()
    mock_post_ctx.__aenter__.return_value = mock_resp_obj
    mock_post_ctx.__aexit__.return_value = None

    # 2. atomic 'ClientSession' context
    mock_session_ctx = MagicMock()
    mock_session_ctx.post.return_value = mock_post_ctx

    mock_session_cls_ctx = MagicMock()
    mock_session_cls_ctx.__aenter__.return_value = mock_session_ctx
    mock_session_cls_ctx.__aexit__.return_value = None
    
    with patch("aiohttp.ClientSession", return_value=mock_session_cls_ctx):
         # ACT
         response = await app.process_input("COMPILE", mock_operative, session_state)
         
         # ASSERT
         combined = "\n".join(response["lines"])
         assert "Hello Test" in combined
         assert "ACCESS_KEY_777" in combined # The Glitch!

@pytest.mark.asyncio
async def test_compiler_no_glitch_in_ep1(mock_operative):
    # Setup
    app = CompilerApp()
    session_state = mock_operative.current_task_state
    
    # Force Ep1 (No Glitch)
    session_state["active_mission"] = "ep1_boot"
    
    app.code_buffer = ["code"]
    
    # Mock Network
    mock_resp_obj = MagicMock()
    mock_resp_obj.status = 200
    mock_resp_obj.json = AsyncMock(return_value={"exit_code": 0, "output": "Normal", "error": ""})

    mock_post_ctx = MagicMock()
    mock_post_ctx.__aenter__.return_value = mock_resp_obj
    mock_post_ctx.__aexit__.return_value = None

    mock_session_ctx = MagicMock()
    mock_session_ctx.post.return_value = mock_post_ctx

    mock_session_cls_ctx = MagicMock()
    mock_session_cls_ctx.__aenter__.return_value = mock_session_ctx
    mock_session_cls_ctx.__aexit__.return_value = None

    with patch("aiohttp.ClientSession", return_value=mock_session_cls_ctx):
         # ACT
         response = await app.process_input("COMPILE", mock_operative, session_state)
         
         # ASSERT
         combined = "\n".join(response["lines"])
         assert "Normal" in combined
         assert "ACCESS_KEY_777" not in combined # Should NOT leak
