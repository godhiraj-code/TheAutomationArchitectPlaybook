"""The lab framework, split into the four layers from Chapter 17.

    tests/                  Test layer: intent and assertions only
    labkit/business/        Business layer: page objects with domain actions
    labkit/core/            Core layer: elements, waits, recovery, API and data helpers
    labkit/infrastructure/  Infrastructure layer: config, drivers, server, artifacts, pytest wiring

Each layer may import only the layer directly below it (and outside packages).
tests/architecture/test_layer_rules.py checks this on every run.
"""
