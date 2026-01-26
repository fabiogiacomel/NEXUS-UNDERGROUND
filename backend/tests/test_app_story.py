import pytest
from backend.nexus.core.apps.story_mode import StoryModeApp

@pytest.mark.asyncio
async def test_story_app_lore_priority(mock_operative):
    app = StoryModeApp()
    session_state = mock_operative.current_task_state
    
    # Load Ep1
    await app.process_input("load ep1", mock_operative, session_state)
    
    # Test Lore Priority
    # Input triggers both Lore (tech_boot_def) and potentially Command (boot)
    # Actually, let's use the verified example: "explique o processo de boot"
    response = await app.process_input("explique o processo de boot", mock_operative, session_state)
    
    combined_response = "\n".join(response["lines"])
    
    # Should contain Lore response
    assert "fluxo sagrado é: Energia" in combined_response or "corrida de bastão" in combined_response
    # Should NOT contain Action response (End Game)
    assert "SYSTEM CHECK... KERNEL LOADING" not in combined_response

@pytest.mark.asyncio
async def test_story_app_command_execution(mock_operative):
    app = StoryModeApp()
    session_state = mock_operative.current_task_state
    
    # Load Ep1
    await app.process_input("load ep1", mock_operative, session_state)
    
    # Send Action Logic
    response = await app.process_input("boot", mock_operative, session_state)
    
    combined_response = "\n".join(response["lines"])
    assert "SYSTEM CHECK... KERNEL LOADING" in combined_response
    assert response["phase_update"] == "MISSION_COMPLETE"
