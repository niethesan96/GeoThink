# visual_demo.py
"""
Self-Healing Visual Demo Mode for GeoThink
Provides animated, colored, visually prominent indicators for agent pipeline progress.
"""

from typing import List, Dict, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum


class AgentStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    REPAIRING = "repairing"
    SKIPPED = "skipped"


@dataclass
class AgentStep:
    name: str
    status: AgentStatus = AgentStatus.PENDING
    message: str = ""
    duration_ms: int = 0
    repair_count: int = 0
    icon: str = ""
    color: str = ""


class VisualDemoTracker:
    """Tracks pipeline execution with visual-friendly state management."""

    AGENT_CONFIG = {
        "HazardClassifier": {"icon": "🌊", "color": "#3498db"},
        "Librarian": {"icon": "📚", "color": "#9b59b6"},
        "Director": {"icon": "🎬", "color": "#e74c3c"},
        "Validator": {"icon": "✅", "color": "#2ecc71"},
        "Executor": {"icon": "⚙️", "color": "#f39c12"},
    }

    def __init__(self):
        self.steps: List[AgentStep] = []
        self.logs: List[str] = []
        self.current_step_idx = -1
        self.overall_status = AgentStatus.PENDING

    def add_step(self, name: str) -> int:
        config = self.AGENT_CONFIG.get(name, {"icon": "🔹", "color": "#95a5a6"})
        step = AgentStep(name=name, icon=config["icon"], color=config["color"])
        self.steps.append(step)
        return len(self.steps) - 1

    def start_step(self, idx: int, message: str = ""):
        if 0 <= idx < len(self.steps):
            self.steps[idx].status = AgentStatus.RUNNING
            self.steps[idx].message = message
            self.current_step_idx = idx

    def complete_step(self, idx: int, message: str = "", duration_ms: int = 0):
        if 0 <= idx < len(self.steps):
            self.steps[idx].status = AgentStatus.SUCCESS
            self.steps[idx].message = message
            self.steps[idx].duration_ms = duration_ms

    def fail_step(self, idx: int, message: str = ""):
        if 0 <= idx < len(self.steps):
            self.steps[idx].status = AgentStatus.FAILED
            self.steps[idx].message = message

    def repair_step(self, idx: int, attempt: int, message: str = ""):
        if 0 <= idx < len(self.steps):
            self.steps[idx].status = AgentStatus.REPAIRING
            self.steps[idx].repair_count = attempt
            self.steps[idx].message = message

    def add_log(self, message: str):
        self.logs.append(message)

    def _get_status_style(self, step: AgentStep):
        styles = {
            AgentStatus.PENDING: ("⏳", "#bdc3c7", "2px dashed #bdc3c7", "opacity:0.5"),
            AgentStatus.RUNNING: ("▶️", step.color, "2px solid " + step.color, "animation:pulse 1.5s infinite"),
            AgentStatus.SUCCESS: ("✅", "#27ae60", "2px solid #27ae60", ""),
            AgentStatus.FAILED: ("❌", "#e74c3c", "2px solid #e74c3c", ""),
            AgentStatus.REPAIRING: ("🔧", "#f39c12", "2px solid #f39c12", "animation:pulse 1s infinite"),
            AgentStatus.SKIPPED: ("⏭️", "#95a5a6", "2px dashed #95a5a6", "opacity:0.4"),
        }
        return styles[step.status]

    def render_progress_html(self) -> str:
        html_parts = [
            '<div style="font-family:system-ui,sans-serif;max-width:800px;">',
            '<h3 style="margin-bottom:15px;">🤖 Agent Pipeline Execution</h3>',
            '<div style="display:flex;flex-direction:column;gap:8px;">'
        ]

        for step in self.steps:
            icon, color, border, animation = self._get_status_style(step)

            repair_badge = ""
            if step.repair_count > 0:
                repair_badge = '<span style="background:#f39c12;color:white;padding:2px 8px;border-radius:10px;font-size:11px;margin-left:8px;">🔧 Repaired ' + str(step.repair_count) + 'x</span>'

            duration_badge = ""
            if step.duration_ms > 0:
                duration_badge = '<span style="color:#7f8c8d;font-size:12px;margin-left:8px;">(' + str(round(step.duration_ms/1000, 1)) + 's)</span>'

            message_html = ""
            if step.message:
                message_html = '<div style="font-size:12px;color:#555;margin-top:4px;padding-left:32px;">' + step.message + '</div>'

            step_html = (
                '<div style="padding:10px 15px;border-radius:8px;border:' + border + 
                ';background:linear-gradient(135deg,' + color + '10,' + color + '05);' + animation + '">'
                '<div style="display:flex;align-items:center;">'
                '<span style="font-size:20px;margin-right:10px;">' + step.icon + '</span>'
                '<span style="font-weight:600;color:' + color + ';font-size:14px;">' + step.name + '</span>'
                '<span style="margin-left:auto;font-size:16px;">' + icon + '</span>'
                + repair_badge + duration_badge +
                '</div>' + message_html + '</div>'
            )
            html_parts.append(step_html)

        if self.overall_status == AgentStatus.SUCCESS:
            html_parts.append(
                '<div style="margin-top:15px;padding:12px;background:#d5f4e6;border:2px solid #27ae60;'
                'border-radius:8px;text-align:center;">'
                '<span style="font-size:18px;">🎉</span>'
                '<span style="font-weight:bold;color:#27ae60;"> Pipeline Complete — All Agents Successful</span>'
                '</div>'
            )
        elif self.overall_status == AgentStatus.FAILED:
            html_parts.append(
                '<div style="margin-top:15px;padding:12px;background:#fadbd8;border:2px solid #e74c3c;'
                'border-radius:8px;text-align:center;">'
                '<span style="font-size:18px;">💥</span>'
                '<span style="font-weight:bold;color:#e74c3c;"> Pipeline Failed — See Logs</span>'
                '</div>'
            )

        html_parts.append(
            '<style>@keyframes pulse{0%{box-shadow:0 0 0 0 rgba(52,152,219,0.4)}'
            '70%{box-shadow:0 0 0 10px rgba(52,152,219,0)}'
            '100%{box-shadow:0 0 0 0 rgba(52,152,219,0)}}</style>'
            '</div></div>'
        )

        return "".join(html_parts)

    def render_repair_timeline(self) -> str:
        repairs = [(i, s) for i, s in enumerate(self.steps) if s.repair_count > 0]
        if not repairs:
            return ""

        html = [
            '<div style="margin-top:20px;padding:15px;background:#fef9e7;border-radius:8px;">',
            '<h4 style="color:#b7950b;margin-bottom:10px;">🔧 Self-Healing Timeline</h4>',
            '<div style="border-left:3px solid #f39c12;padding-left:15px;">'
        ]

        for idx, step in repairs:
            html.append(
                '<div style="margin-bottom:10px;">'
                '<span style="font-weight:bold;color:#e67e22;">' + step.icon + ' ' + step.name + '</span>'
                '<span style="color:#7f8c8d;"> — ' + str(step.repair_count) + ' repair attempt(s)</span>'
                '<div style="font-size:12px;color:#555;margin-top:2px;">' + step.message + '</div>'
                '</div>'
            )

        html.append('</div></div>')
        return "".join(html)

    def render_summary_card(self) -> str:
        total = len(self.steps)
        success = sum(1 for s in self.steps if s.status == AgentStatus.SUCCESS)
        repairs = sum(s.repair_count for s in self.steps)

        return (
            '<div style="display:flex;gap:15px;margin-top:15px;">'
            '<div style="flex:1;padding:10px;background:#eaf2f8;border-radius:8px;text-align:center;">'
            '<div style="font-size:24px;font-weight:bold;color:#3498db;">' + str(total) + '</div>'
            '<div style="font-size:12px;color:#555;">Agents</div></div>'
            '<div style="flex:1;padding:10px;background:#d5f4e6;border-radius:8px;text-align:center;">'
            '<div style="font-size:24px;font-weight:bold;color:#27ae60;">' + str(success) + '</div>'
            '<div style="font-size:12px;color:#555;">Successful</div></div>'
            '<div style="flex:1;padding:10px;background:#fef9e7;border-radius:8px;text-align:center;">'
            '<div style="font-size:24px;font-weight:bold;color:#f39c12;">' + str(repairs) + '</div>'
            '<div style="font-size:12px;color:#555;">Repairs</div></div>'
            '</div>'
        )


def create_demo_mode_callback(tracker: VisualDemoTracker) -> Callable:
    """Creates a log callback that updates the visual tracker in real-time."""
    def callback(msg: str):
        tracker.add_log(msg)

        if "[HazardClassifier]" in msg and "Analyzing" in msg:
            idx = tracker.add_step("HazardClassifier")
            tracker.start_step(idx, "Classifying flood hazard mode...")
        elif "[HazardClassifier] Mode:" in msg:
            for i, s in enumerate(tracker.steps):
                if s.name == "HazardClassifier":
                    tracker.complete_step(i, msg.split("Mode:")[1].strip() if "Mode:" in msg else "")

        elif "[Librarian]" in msg and "Fetching" in msg:
            idx = tracker.add_step("Librarian")
            tracker.start_step(idx, "Fetching GIS documentation...")
        elif "[Librarian] ✓ Documentation" in msg:
            for i, s in enumerate(tracker.steps):
                if s.name == "Librarian":
                    tracker.complete_step(i, "Documentation enriched")

        elif "[Director]" in msg and "Planning" in msg:
            idx = tracker.add_step("Director")
            tracker.start_step(idx, "Planning workflow...")
        elif "[Director] ✓ Planned" in msg:
            for i, s in enumerate(tracker.steps):
                if s.name == "Director":
                    tracker.complete_step(i, "Workflow generated")

        elif "[Validator]" in msg and "Checking" in msg:
            idx = tracker.add_step("Validator")
            tracker.start_step(idx, "Validating schema...")
        elif "[Validator] ✓ Workflow validated" in msg:
            for i, s in enumerate(tracker.steps):
                if s.name == "Validator":
                    tracker.complete_step(i, "Schema valid")
        elif "[Validator] Self-healed" in msg:
            for i, s in enumerate(tracker.steps):
                if s.name == "Validator":
                    repairs = int(msg.split("healed ")[1].split(" ")[0]) if "healed " in msg else 1
                    tracker.repair_step(i, repairs, "Auto-repaired validation errors")
                    tracker.complete_step(i, "Validated after " + str(repairs) + " repair(s)")

        elif "[Executor]" in msg and "Starting" in msg:
            idx = tracker.add_step("Executor")
            tracker.start_step(idx, "Executing GIS pipeline...")
        elif "[Executor] ✓ All" in msg:
            for i, s in enumerate(tracker.steps):
                if s.name == "Executor":
                    tracker.complete_step(i, "All steps complete")
        elif "[Executor] ✗ Execution failed" in msg:
            for i, s in enumerate(tracker.steps):
                if s.name == "Executor":
                    tracker.fail_step(i, "Execution failed")
        elif "[RuntimeRepair]" in msg and "Repair" in msg:
            for i, s in enumerate(tracker.steps):
                if s.name == "Executor":
                    tracker.repair_step(i, 1, "Runtime failure recovered")

        elif "[Orchestrator] ✓ Pipeline finished" in msg:
            tracker.overall_status = AgentStatus.SUCCESS
        elif "[ERROR]" in msg:
            tracker.overall_status = AgentStatus.FAILED

    return callback