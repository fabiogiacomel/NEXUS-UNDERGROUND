import pytest
from backend.nexus.core.kernel import NexusKernel

@pytest.mark.asyncio
async def test_kernel_initial_state(kernel):
    assert kernel is not None
    assert kernel.app_instances == {}

@pytest.mark.asyncio
async def test_kernel_native_commands(kernel, mock_operative):
    # Test help
    response = await kernel.input("help", mock_operative, None)
    assert "SHELL COMMANDS:" in "\n".join(response["lines"])
    
    # Test whoami
    response = await kernel.input("whoami", mock_operative, None)
    assert "USER: TestUser" in "\n".join(response["lines"])

@pytest.mark.asyncio
async def test_kernel_app_routing(kernel, mock_operative):
    # 1. Launch nexus_stories
    response = await kernel.input("nexus_stories", mock_operative, None)
    
    # Check if app started
    assert "sys_active_app" in mock_operative.current_task_state
    assert mock_operative.current_task_state["sys_active_app"] == "nexus_stories"
    assert "StoryModeApp" in str(type(kernel.app_instances.get(f"{mock_operative.id}_nexus_stories")))

@pytest.mark.asyncio
async def test_kernel_invalid_command(kernel, mock_operative):
    response = await kernel.input("invalid_cmd_xyz", mock_operative, None)
    assert "command not found" in response["lines"][0]
