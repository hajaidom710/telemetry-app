"""
Infrastructure layer for external system integration.

This module contains adapters that:
- Convert external formats to domain models
- Isolate framework/SDK-specific code
- Provide pluggable implementations
- Can be tested independently

Adapters:
- iracing_adapter: iRacing SDK telemetry ingestion
"""
