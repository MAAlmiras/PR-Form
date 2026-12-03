"""Tiny BPMN 2.0 generator with automatic grid layout, bilingual labels and Almiras colours.

Describe a process as lanes, nodes on a (column, lane, sub-row) grid and flows with a
routing hint; get back BPMN 2.0 XML with full diagram interchange (DI), so it renders in
bpmn-js and opens in standard BPMN tools (Camunda Modeler, bpmn.io, Signavio...).

Text can be a plain string or an (english, arabic) tuple. With rtl=True the layout is
mirrored so the process starts on the right, as Arabic readers expect.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from xml.sax.saxutils import escape

SIZES = {
    "startEvent": (36, 36), "endEvent": (36, 36), "intermediateThrowEvent": (36, 36),
    "exclusiveGateway": (50, 50), "parallelGateway": (50, 50), "inclusiveGateway": (50, 50),
    "task": (130, 80), "userTask": (130, 80), "serviceTask": (130, 80), "sendTask": (130, 80),
    "callActivity": (130, 80), "subProcess": (130, 80),
}
COL_W, LANE_LABEL, POOL_LABEL, LEFT_PAD = 165, 30, 30, 40

# Almiras palette for BPMN shapes: (fill, stroke)
NAVY, SAND, WHITE, RED700, RED100, PEACH200 = "#0b2a3c", "#ffeee8", "#ffffff", "#9b3317", "#f9e4dd", "#ffd0be"
STYLE = {
    "userTask": (WHITE, NAVY), "callActivity": (WHITE, NAVY),
    "serviceTask": (SAND, NAVY), "sendTask": (SAND, NAVY),
    "subProcess": (PEACH200, NAVY),
    "exclusiveGateway": (WHITE, NAVY), "parallelGateway": (WHITE, NAVY), "inclusiveGateway": (WHITE, NAVY),
    "startEvent": (WHITE, NAVY), "endEvent": (WHITE, NAVY),
}
RETURN_STYLE = (RED100, RED700)


def tr(text, lang: str) -> str:
    if isinstance(text, tuple):
        return text[1] if lang == "ar" else text[0]
    return text


@dataclass
class Node:
    id: str
    kind: str
    name: object
    lane: str
    col: float
    row: int = 0
    attrs: dict = field(default_factory=dict)
    ret: bool = False         # part of the return / rejection path
    label: str = ""            # gateway label position override: "below"


@dataclass
class Flow:
    id: str
    src: str
    dst: str
    name: object = ""
    route: str = "h"          # h: straight, vh: vertical then horizontal, hv: horizontal then vertical
    ret: bool = False


@dataclass
class Note:
    id: str
    text: object
    target: str
    dx: int = 0
    dy: int = -90
    w: int = 200
    h: int = 60


class Process:
    def __init__(self, pid: str, pool_name, lanes: list):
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
            boxes[lid] = (y, rows * self.row_h)
            y += rows * self.row_h
        return boxes, y

    def _geom(self, n: Node, lanes, max_col, rtl):
        w, h = SIZES[n.kind]
        ly, _ = lanes[n.lane]
        col = max_col - n.col if rtl else n.col
        cx = POOL_LABEL + LANE_LABEL + LEFT_PAD + col * COL_W + 65
        cy = ly + n.row * self.row_h + self.row_h / 2
        return cx - w / 2, cy - h / 2, w, h

    @staticmethod
    def _points(f: Flow, g):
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
        start = (sx + sw, scy) if tcx > scx else (sx, scy)
        end = (tcx, ty) if tcy > scy else (tcx, ty + th)
        return [start, (tcx, scy), end]

    # ---- XML --------------------------------------------------------------------
    def to_xml(self, title, lang: str = "en", rtl: bool = False) -> str:
        T = lambda s: escape(tr(s, lang))
        lanes, total_h = self._lane_box()
        max_col = max(n.col for n in self.nodes.values())
        g = {nid: self._geom(n, lanes, max_col, rtl) for nid, n in self.nodes.items()}
        pool_w = POOL_LABEL + LANE_LABEL + LEFT_PAD * 2 + (max_col + 1) * COL_W
        incoming = {nid: [] for nid in self.nodes}
        outgoing = {nid: [] for nid in self.nodes}
        for f in self.flows:
            outgoing[f.src].append(f.id)
            incoming[f.dst].append(f.id)

        P = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<bpmn:definitions xmlns:bpmn="http://www.omg.org/spec/BPMN/20100524/MODEL" '
             'xmlns:bpmndi="http://www.omg.org/spec/BPMN/20100524/DI" '
             'xmlns:dc="http://www.omg.org/spec/DD/20100524/DC" '
             'xmlns:di="http://www.omg.org/spec/DD/20100524/DI" '
             'xmlns:color="http://www.omg.org/spec/BPMN/non-normative/color/1.0" '
             'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
             f'id="Defs_{self.pid}" targetNamespace="https://almiras.sa/bpmn" '
             f'exporter="Almiras bpmn_gen" exporterVersion="2.0" xml:lang="{lang}">',
             f'  <bpmn:collaboration id="Collab_{self.pid}">',
             f'    <bpmn:participant id="Pool_{self.pid}" name="{T(self.pool_name)}" processRef="{self.pid}" />',
             '  </bpmn:collaboration>',
             f'  <bpmn:process id="{self.pid}" name="{T(title)}" isExecutable="false">',
             f'    <bpmn:laneSet id="LaneSet_{self.pid}">']
        for lid, lname, _ in self.lanes:
            P.append(f'      <bpmn:lane id="{lid}" name="{T(lname)}">')
            P += [f'        <bpmn:flowNodeRef>{n.id}</bpmn:flowNodeRef>' for n in self.nodes.values() if n.lane == lid]
            P.append('      </bpmn:lane>')
        P.append('    </bpmn:laneSet>')
        for n in self.nodes.values():
            extra = "".join(f' {k}="{escape(str(v))}"' for k, v in n.attrs.items())
            P.append(f'    <bpmn:{n.kind} id="{n.id}" name="{T(n.name)}"{extra}>')
            P += [f'      <bpmn:incoming>{fid}</bpmn:incoming>' for fid in incoming[n.id]]
            P += [f'      <bpmn:outgoing>{fid}</bpmn:outgoing>' for fid in outgoing[n.id]]
            P.append(f'    </bpmn:{n.kind}>')
        for f in self.flows:
            P.append(f'    <bpmn:sequenceFlow id="{f.id}" name="{T(f.name)}" sourceRef="{f.src}" targetRef="{f.dst}" />')
        for t in self.notes:
            P.append(f'    <bpmn:textAnnotation id="{t.id}"><bpmn:text>{T(t.text)}</bpmn:text></bpmn:textAnnotation>')
            P.append(f'    <bpmn:association id="Assoc_{t.id}" sourceRef="{t.target}" targetRef="{t.id}" />')
        P.append('  </bpmn:process>')

        col = lambda fill, stroke: f' color:background-color="{fill}" color:border-color="{stroke}"'
        P.append(f'  <bpmndi:BPMNDiagram id="Diagram_{self.pid}">')
        P.append(f'    <bpmndi:BPMNPlane id="Plane_{self.pid}" bpmnElement="Collab_{self.pid}">')
        P.append(f'      <bpmndi:BPMNShape id="Pool_{self.pid}_di" bpmnElement="Pool_{self.pid}" isHorizontal="true"{col(WHITE, NAVY)}>'
                 f'<dc:Bounds x="0" y="0" width="{pool_w}" height="{total_h}" /></bpmndi:BPMNShape>')
        for lid, _, _ in self.lanes:
            ly, lh = lanes[lid]
            P.append(f'      <bpmndi:BPMNShape id="{lid}_di" bpmnElement="{lid}" isHorizontal="true"{col(WHITE, NAVY)}>'
                     f'<dc:Bounds x="{POOL_LABEL}" y="{ly}" width="{pool_w - POOL_LABEL}" height="{lh}" /></bpmndi:BPMNShape>')
        for n in self.nodes.values():
            x, y, w, h = g[n.id]
            label = ""
            if n.kind.endswith("Event"):
                label = f'<bpmndi:BPMNLabel><dc:Bounds x="{x + w / 2 - 60:.0f}" y="{y + h + 6:.0f}" width="120" height="40" /></bpmndi:BPMNLabel>'
            elif n.kind.endswith("Gateway") and n.label == "below":
                label = f'<bpmndi:BPMNLabel><dc:Bounds x="{x + w / 2 - 60:.0f}" y="{y + h + 6:.0f}" width="120" height="40" /></bpmndi:BPMNLabel>'
            elif n.kind.endswith("Gateway"):
                # above the incoming side, clear of flows leaving top, bottom and the far side
                lx = x + w + 2 if rtl else x - 112
                label = f'<bpmndi:BPMNLabel><dc:Bounds x="{lx:.0f}" y="{y - 48:.0f}" width="110" height="40" /></bpmndi:BPMNLabel>'
            exp = ' isExpanded="false"' if n.kind == "subProcess" else ""
            fill, stroke = RETURN_STYLE if n.ret else STYLE[n.kind]
            P.append(f'      <bpmndi:BPMNShape id="{n.id}_di" bpmnElement="{n.id}"{exp}{col(fill, stroke)}>'
                     f'<dc:Bounds x="{x:.0f}" y="{y:.0f}" width="{w}" height="{h}" />{label}</bpmndi:BPMNShape>')
        for f in self.flows:
            pts = self._points(f, g)
            wps = "".join(f'<di:waypoint x="{px:.0f}" y="{py:.0f}" />' for px, py in pts)
            label = ""
            if tr(f.name, lang):
                (x1, y1), (x2, y2) = pts[0], pts[1]
                if abs(y1 - y2) < 1:
                    lx, ly = (x1 + 8, y1 - 26) if x2 > x1 else (x1 - 98, y1 + 6)
                else:
                    lx, ly = (x1 + 6, (y1 + y2) / 2 - 14) if not rtl else (x1 - 96, (y1 + y2) / 2 - 14)
                label = f'<bpmndi:BPMNLabel><dc:Bounds x="{lx:.0f}" y="{ly:.0f}" width="90" height="28" /></bpmndi:BPMNLabel>'
            stroke = RED700 if f.ret else NAVY
            P.append(f'      <bpmndi:BPMNEdge id="{f.id}_di" bpmnElement="{f.id}" color:border-color="{stroke}">{wps}{label}</bpmndi:BPMNEdge>')
        for t in self.notes:
            x, y, w, h = g[t.target]
            cx = x + w / 2
            ax = (cx - t.dx - t.w) if rtl else (cx + t.dx)
            ay = y + t.dy
            P.append(f'      <bpmndi:BPMNShape id="{t.id}_di" bpmnElement="{t.id}" color:border-color="#5e7580">'
                     f'<dc:Bounds x="{ax:.0f}" y="{ay:.0f}" width="{t.w}" height="{t.h}" /></bpmndi:BPMNShape>')
            P.append(f'      <bpmndi:BPMNEdge id="Assoc_{t.id}_di" bpmnElement="Assoc_{t.id}" color:border-color="#5e7580">'
                     f'<di:waypoint x="{cx:.0f}" y="{y if t.dy < 0 else y + h:.0f}" />'
                     f'<di:waypoint x="{(ax + t.w - 10) if rtl else (ax + 10):.0f}" y="{ay + (t.h if t.dy < 0 else 0):.0f}" /></bpmndi:BPMNEdge>')
        P += ['    </bpmndi:BPMNPlane>', '  </bpmndi:BPMNDiagram>', '</bpmn:definitions>']
        return "\n".join(P)
