#!/usr/bin/env python3
"""The tone when fast forward ends by itself (aircraft/common/sounds/time_back.wav), the same in every aircraft: related to an autopilot disconnect tone, but no real aircraft has it:
two notes in turns that become slower and lower, like something that runs down. usage: .venv/bin/python tools/audio/time_back.py"""
import os, numpy as np
from dsp import SR, save
notes = [(1480, .035), (990, .035), (1480, .040), (990, .045), (1320, .055), (880, .070), (1175, .090), (784, .120), (988, .150), (659, .260)]
f = np.concatenate([np.full(int(d * SR), float(q)) for q, d in notes]); p = 2 * np.pi * np.cumsum(f) / SR
g = np.concatenate([np.minimum(1, np.minimum(np.arange(int(d * SR)) / (.002 * SR), np.arange(int(d * SR))[::-1] / (.004 * SR))) * np.exp(-np.arange(int(d * SR)) / SR / .22) for _, d in notes])
y = (np.sin(p) + .28 * np.sin(3 * p) + .10 * np.sin(5 * p)) * g
save(os.path.join(os.path.dirname(__file__), '../../aircraft/common/sounds/time_back.wav'), np.concatenate([y, np.zeros(int(.05 * SR))]), peak=.8)
