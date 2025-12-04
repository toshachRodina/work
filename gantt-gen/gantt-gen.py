import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# ==========================================
# USER CONFIGURATION SECTION
# Edit this list to change the project plan.
# 'duration': Days to complete the task.
# 'dependency': The 'id' of the task that must finish before this one starts.
#               Use None if it starts on Day 0.
# ==========================================

project_tasks = [
    {"id": "t1", "name": "Environment & Access Setup", "duration": 5, "dependency": None, "phase": "Setup"},
    
    # Building the 6 Assets (Staggered starts for realism)
    {"id": "t2", "name": "Build: Report Dates & Leave Calendar", "duration": 10, "dependency": "t1", "phase": "Build"},
    {"id": "t3", "name": "Build: Org Hierarchy (Pos-to-Rep)", "duration": 15, "dependency": "t1", "phase": "Build"},
    {"id": "t4", "name": "Build: Staff & Position Attributes", "duration": 15, "dependency": "t2", "phase": "Build"},
    {"id": "t5", "name": "Build: Leave Entitlements (Complex)", "duration": 20, "dependency": "t3", "phase": "Build"},
    
    # Comparison & Validation
    {"id": "t6", "name": "Run Comparative Benchmarks (Oracle vs DB)", "duration": 10, "dependency": "t5", "phase": "Verify"},
    
    # Iteration
    {"id": "t7", "name": "Defect Triage & Code Fixes", "duration": 15, "dependency": "t6", "phase": "Fix"},
    
    # Downstream & Sign-off
    {"id": "t8", "name": "Run Downstream Reporting Scripts", "duration": 2, "dependency": "t7", "phase": "Verify"},
    {"id": "t9", "name": "Final Stakeholder Sign-off", "duration": 5, "dependency": "t8", "phase": "Sign-off"},
]

# ==========================================
# LOGIC SECTION (DO NOT EDIT BELOW THIS LINE)
# ==========================================

def calculate_schedule(tasks):
    """Calculates start and end days based on dependencies."""
    schedule = {}
    
    # Simple topological sort not strictly needed if user defines dependencies chronologically,
    # but we handle out-of-order definition by multiple passes or recursion. 
    # Here we assume a valid dependency chain exists (DAG).
    
    processed = []
    
    while len(processed) < len(tasks):
        for task in tasks:
            if task["id"] in schedule:
                continue
                
            dep_id = task["dependency"]
            
            if dep_id is None:
                start_day = 0
                schedule[task["id"]] = {"start": start_day, "end": start_day + task["duration"]}
                processed.append(task["id"])
            elif dep_id in schedule:
                start_day = schedule[dep_id]["end"]
                schedule[task["id"]] = {"start": start_day, "end": start_day + task["duration"]}
                processed.append(task["id"])
                
    return schedule

def create_gantt(tasks):
    schedule = calculate_schedule(tasks)
    
    # Plot Setup
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Colors for Phases
    colors = {
        "Setup": "#95a5a6",   # Grey
        "Build": "#3498db",   # Blue
        "Verify": "#f1c40f",  # Yellow
        "Fix": "#e74c3c",     # Red
        "Sign-off": "#2ecc71" # Green
    }
    
    # Y-positions
    y_pos = range(len(tasks))
    
    # Draw Bars
    for i, task in enumerate(reversed(tasks)): # Reverse so first task is at top
        timing = schedule[task["id"]]
        start = timing["start"]
        duration = task["duration"]
        phase_color = colors.get(task.get("phase", "Setup"), "#34495e")
        
        ax.barh(i, duration, left=start, height=0.6, align='center', color=phase_color, alpha=0.9, edgecolor='black')
        
        # Add labels inside or next to bars
        text_x = start + 1
        ax.text(text_x, i, f"{task['name']} ({duration}d)", va='center', ha='left', color='white' if duration > 5 else 'black', fontsize=9, fontweight='bold')

    # Formatting Axes
    ax.set_yticks(range(len(tasks)))
    ax.set_yticklabels([t["name"] for t in reversed(tasks)])
    
    # Calculate total duration for X-axis limit
    total_days = max([schedule[t["id"]]["end"] for t in tasks])
    ax.set_xlim(0, total_days + 5)
    
    # Convert X-axis to Weeks
    def days_to_weeks(x, pos):
        return f"Week {int(x/7)}"
    
    ax.xaxis.set_major_formatter(plt.FuncFormatter(days_to_weeks))
    ax.xaxis.set_major_locator(plt.MultipleLocator(14)) # Mark every 2 weeks
    
    # Aesthetics
    ax.set_xlabel("Project Timeline (Relative Weeks)")
    ax.set_title("BVT Strategy: Comparative Benchmarking Plan (3 Months)", fontsize=14, fontweight='bold', pad=20)
    ax.grid(True, axis='x', linestyle='--', alpha=0.5)
    
    # Legend
    handles = [mpatches.Patch(color=c, label=p) for p, c in colors.items()]
    ax.legend(handles=handles, loc='lower right', title="Project Phase")
    
    plt.tight_layout()
    plt.show()

# Run the Generator
if __name__ == "__main__":
    create_gantt(project_tasks)