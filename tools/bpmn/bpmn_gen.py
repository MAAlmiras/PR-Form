"""Tiny BPMN 2.0 generator with automatic grid layout.

Describe a process as lanes, nodes on a (column, lane, sub-row) grid and flows with a
routing hint; get back BPMN 2.0 XML with full diagram interchange (DI) so it renders in
bpmn-js and opens in standard BPMN tools (Camunda Modeler, bpmn.io, Signavio...).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from xml.sax.saxutils import escape

SIZES = {
    "startEvent": (36, 36), "endEvent": (36, 36), "intermediateThrowEvent": (36, 36),
    "exclusiveGateway": (50, 50), "parallelGateway": (50, 50),
    "task": (130, 80), "userTask": (130, 80), "serviceTask": (130, 80), "sendTask": (130, 80),
    "callActivity": (130, 80), "subProcess": (130, 80),
}
COL_W, LANE_LABEL, POOL_LABEL, LEFT_PAD = 170, 30, 30, 40


@dataclass
class Node:
    id: str
    kind: str
    name: str
    lane: str
    col: float
    row: int = 0              # sub-row inside the lane
    attrs: dict = field(default_factory=dict)


@dataclass
class Flow:
    id: str
    src: str
    dst: str
    name: str = ""
    route: str = "h"          # h: straight, vh: vertical then horizontal, hv: horizontal then vertical
    default: bool = False


@dataclass
class Note:
    id: str
    text: str
    target: str
    dx: int = 0
    dy: int = -90
    w: int = 200
    h: int = 60


class Process:
    def __init__(self, pid: str, pool_name: str, lanes: list[tuple[str, str, int]]):
        """lanes: (id, name, number of sub-rows)."""
        self.pid, self.pool_name, self.lanes = pid, pool_name, lanes
        self.nodes: dict[str, Node] = {}
        self.flows: list[Flow] = []
        self.notes: list[Note] = []
        self.row_h = 130

    def node(self, *a, **k):
        n = Node(*a, **k)
        self.nodes[n.id] = n
        return n

    def flow(self, *a, **k):
        self.flows.append(Flow(*a, **k))

    def note(self, *a, **k):
        self.notes.append(Note(*a, **k))

    # ---- layout -----------------------------------------------------------------
    def _lane_box(self):
        boxes, y = {}, 0
        for lid, _, rows in self.lanes:
            h = rows * self.row_h
            boxes[lid] = (y, h)
            y += h
        return boxes, y

    def _geom(self, n: Node, lanes):
        w, h = SIZES[n.kind]
        ly, _ = lanes[n.lane]
        cx = POOL_LABEL + LANE_LABEL + LEFT_PAD + n.col * COL_W + 65
        cy = ly + n.row * self.row_h + self.row_h / 2
        return cx - w / 2, cy - h / 2, w, h

    def _points(self, f: Flow, g):
        sx, sy, sw, sh = g[f.src]
        tx, ty, tw, th = g[f.dst]
        scx, scy, tcx, tcy = sx + sw / 2, sy + sh / 2, tx + tw / 2, ty + th / 2
        if f.route == "h":
            if abs(scy - tcy) < 1:
                return [(sx + sw, scy), (tx, tcy)] if tcx > scx else [(sx, scy), (tx + tw, tcy)]
            if abs(scx - tcx) < 1:
                return [(scx, sy + sh), (tcx, ty)] if tcy > scy else [(scx, sy), (tcx, ty + th)]
        if f.route in ("h", "vh"):
            start = (scx, sy + sh) if tcy > scy else (scx, sy)
            end = (tx, tcy) if tcx > scx else (tx + tw, tcy)
            return [start, (scx, tcy), end]
        # hv
        start = (sx + sw, scy) if tcx > scx else (sx, scy)
        end = (tcx, ty) if tcy > scy else (tcx, ty + th)
        return [start, (tcx, scy), end]

    # ---- XML --------------------------------------------------------------------
    def to_xml(self, title: str) -> str:
        lanes, total_h = self._lane_box()
        g = {nid: self._geom(n, lanes) for nid, n in self.nodes.items()}
        max_col = max(n.col for n in self.nodes.values())
        pool_w = POOL_LABEL + LANE_LABEL + LEFT_PAD * 2 + (max_col + 1) * COL_W
        incoming = {nid: [] for nid in self.nodes}
        outgoing = {nid: [] for nid in self.nodes}
        for f in self.flows:
            outgoing[f.src].append(f.id)
            incoming[f.dst].append(f.id)

        P = []
        P.append('<?xml version="1.0" encoding="UTF-8"?>')
        P.append('<bpmn:definitions xmlns:bpmn="http://www.omg.org/spec/BPMN/20100524/MODEL" '
                 'xmlns:bpmndi="http://www.omg.org/spec/BPMN/20100524/DI" '
                 'xmlns:dc="http://www.omg.org/spec/DD/20100524/DC" '
                 'xmlns:di="http://www.omg.org/spec/DD/20100524/DI" '
                 'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
                 f'id="Defs_{self.pid}" targetNamespace="https://almiras.sa/bpmn" '
                 'exporter="Almiras bpmn_gen" exporterVersion="1.0">')
        P.append(f'  <bpmn:collaboration id="Collab_{self.pid}">')
        P.append(f'    <bpmn:participant id="Pool_{self.pid}" name="{escape(self.pool_name)}" processRef="{self.pid}" />')
        P.append('  </bpmn:collaboration>')
        P.append(f'  <bpmn:process id="{self.pid}" name="{escape(title)}" isExecutable="false">')
        P.append(f'    <bpmn:laneSet id="LaneSet_{self.pid}">')
        for lid, lname, _ in self.lanes:
            P.append(f'      <bpmn:lane id="{lid}" name="{escape(lname)}">')
            for n in self.nodes.values():
                if n.lane == lid:
                    P.append(f'        <bpmn:flowNodeRef>{n.id}</bpmn:flowNodeRef>')
            P.append('      </bpmn:lane>')
        P.append('    </bpmn:laneSet>')
        defaults = {f.src: f.id for f in self.flows if f.default}
        for n in self.nodes.values():
            extra = "".join(f' {k}="{escape(str(v))}"' for k, v in n.attrs.items())
            if n.id in defaults:
                extra += f' default="{defaults[n.id]}"'
            P.append(f'    <bpmn:{n.kind} id="{n.id}" name="{escape(n.name)}"{extra}>')
            for fid in incoming[n.id]:
                P.append(f'      <bpmn:incoming>{fid}</bpmn:incoming>')
            for fid in outgoing[n.id]:
                P.append(f'      <bpmn:outgoing>{fid}</bpmn:outgoing>')
            P.append(f'    </bpmn:{n.kind}>')
        for f in self.flows:
            P.append(f'    <bpmn:sequenceFlow id="{f.id}" name="{escape(f.name)}" sourceRef="{f.src}" targetRef="{f.dst}" />')
        for t in self.notes:
            P.append(f'    <bpmn:textAnnotation id="{t.id}"><bpmn:text>{escape(t.text)}</bpmn:text></bpmn:textAnnotation>')
            P.append(f'    <bpmn:association id="Assoc_{t.id}" sourceRef="{t.target}" targetRef="{t.id}" />')
        P.append('  </bpmn:process>')

        P.append(f'  <bpmndi:BPMNDiagram id="Diagram_{self.pid}">')
        P.append(f'    <bpmndi:BPMNPlane id="Plane_{self.pid}" bpmnElement="Collab_{self.pid}">')
        P.append(f'      <bpmndi:BPMNShape id="Pool_{self.pid}_di" bpmnElement="Pool_{self.pid}" isHorizontal="true">'
                 f'<dc:Bounds x="0" y="0" width="{pool_w}" height="{total_h}" /></bpmndi:BPMNShape>')
        for lid, _, _ in self.lanes:
            ly, lh = lanes[lid]
            P.append(f'      <bpmndi:BPMNShape id="{lid}_di" bpmnElement="{lid}" isHorizontal="true">'
                     f'<dc:Bounds x="{POOL_LABEL}" y="{ly}" width="{pool_w - POOL_LABEL}" height="{lh}" /></bpmndi:BPMNShape>')
        for n in self.nodes.values():
            x, y, w, h = g[n.id]
            label = ""
            if n.kind.endswith("Event"):
                lw = 120
                label = f'<bpmndi:BPMNLabel><dc:Bounds x="{x + w / 2 - lw / 2:.0f}" y="{y + h + 6:.0f}" width="{lw}" height="40" /></bpmndi:BPMNLabel>'
            elif n.kind.endswith("Gateway"):
                # top-left, above the incoming line, clear of flows leaving top, bottom and right
                label = f'<bpmndi:BPMNLabel><dc:Bounds x="{x - 112:.0f}" y="{y - 30:.0f}" width="110" height="40" /></bpmndi:BPMNLabel>'
            exp = ' isExpanded="false"' if n.kind == "subProcess" else ""
            P.append(f'      <bpmndi:BPMNShape id="{n.id}_di" bpmnElement="{n.id}"{exp}>'
                     f'<dc:Bounds x="{x:.0f}" y="{y:.0f}" width="{w}" height="{h}" />{label}</bpmndi:BPMNShape>')
        for f in self.flows:
            pts = self._points(f, g)
            wps = "".join(f'<di:waypoint x="{px:.0f}" y="{py:.0f}" />' for px, py in pts)
            label = ""
            if f.name:
                (x1, y1), (x2, y2) = pts[0], pts[1]
                if abs(y1 - y2) < 1:   # horizontal first segment: above the line, next to the source
                    lx, ly = (x1 + 8, y1 - 26) if x2 > x1 else (x1 - 98, y1 + 6)
                else:                  # vertical first segment: right of the line, half way
                    lx, ly = x1 + 6, (y1 + y2) / 2 - 14
                label = f'<bpmndi:BPMNLabel><dc:Bounds x="{lx:.0f}" y="{ly:.0f}" width="90" height="28" /></bpmndi:BPMNLabel>'
            P.append(f'      <bpmndi:BPMNEdge id="{f.id}_di" bpmnElement="{f.id}">{wps}{label}</bpmndi:BPMNEdge>')
        for t in self.notes:
            x, y, w, h = g[t.target]
            ax, ay = x + w / 2 + t.dx, y + t.dy
            P.append(f'      <bpmndi:BPMNShape id="{t.id}_di" bpmnElement="{t.id}">'
                     f'<dc:Bounds x="{ax:.0f}" y="{ay:.0f}" width="{t.w}" height="{t.h}" /></bpmndi:BPMNShape>')
            P.append(f'      <bpmndi:BPMNEdge id="Assoc_{t.id}_di" bpmnElement="Assoc_{t.id}">'
                     f'<di:waypoint x="{x + w / 2:.0f}" y="{y if t.dy < 0 else y + h:.0f}" />'
                     f'<di:waypoint x="{ax + 10:.0f}" y="{ay + (t.h if t.dy < 0 else 0):.0f}" /></bpmndi:BPMNEdge>')
        P.append('    </bpmndi:BPMNPlane>')
        P.append('  </bpmndi:BPMNDiagram>')
        P.append('</bpmn:definitions>')
        return "\n".join(P)
