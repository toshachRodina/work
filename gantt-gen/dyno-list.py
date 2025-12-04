# ==========================================
# UPDATED CONFIGURATION FOR NEW ASSETS
# Replace the previous project_tasks list with this one.
# ==========================================

project_tasks = [
    {"id": "t1", "name": "Environment & Access Setup", "duration": 5, "dependency": None, "phase": "Setup"},
    
    # PHASE 1: The Anchor
    {"id": "t2", "name": "Build: Report Dates (The Anchor)", "duration": 5, "dependency": "t1", "phase": "Build"},
    
    # PHASE 2: Dimension Snaps (Parallel Tracks)
    # Group A: Hierarchy & Leadership
    {"id": "t3", "name": "Build: Org Hierarchy & Leadership Table", "duration": 12, "dependency": "t2", "phase": "Build"},
    # Group B: Attributes & Rewards
    {"id": "t4", "name": "Build: Staff/Pos Attributes & Rewards", "duration": 12, "dependency": "t2", "phase": "Build"},
    
    # PHASE 3: Complex Facts (Dependencies on Snaps)
    {"id": "t5", "name": "Build: Leave Cal & Entitlements", "duration": 15, "dependency": "t4", "phase": "Build"},
    {"id": "t6", "name": "Build: Events Fact (Hire/Exit/Move)", "duration": 20, "dependency": "t4", "phase": "Build"},
    
    # PHASE 4: Validation
    {"id": "t7", "name": "Run Comparative Benchmarks (Oracle vs DB)", "duration": 10, "dependency": "t6", "phase": "Verify"},
    
    # PHASE 5: Iteration & Close
    {"id": "t8", "name": "Defect Triage & Code Fixes", "duration": 15, "dependency": "t7", "phase": "Fix"},
    {"id": "t9", "name": "Run Downstream Reporting Scripts", "duration": 3, "dependency": "t8", "phase": "Verify"},
    {"id": "t10", "name": "Final Stakeholder Sign-off", "duration": 5, "dependency": "t9", "phase": "Sign-off"},
]