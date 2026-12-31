"""Pinned compatibility cells, not arbitrary version/gate overrides."""

import os

PAIRS = {
    "validated": {
        "harness_repository": "deepseek-ai/deepseek-harness",
        "harness_ref": "b830ec950faba0a46dda564be3e2d854afed94f1",
        "harness_version": "0.2.1-rc.5",
        "tui_repository": "ccch1mneyyy/dsh-TUI",
        "tui_ref": "1d0d946f459da5149aba64cc6cc0ef7da304053c",
        "tui_version": "0.18.0",
    },
    # Historical candidate retained for reproducing the pre-merge evidence.
    "candidate-022": {
        "harness_repository": "deepseek-ai/deepseek-harness",
        "harness_ref": "66491b05e3f05ad35bcdd4f6cd7ed26041d9e3db",
        "harness_version": "0.2.2-rc.1",
        "tui_repository": "Lucas2011wastaken/dsh-TUI",
        "tui_ref": "fb0b5325be7704fbdd09a7d7d8d642fca4d42f77",
        "tui_version": "0.18.0",
    },
    # Final squash merge of PR #1886; distinct from the v0.19.0 release commit.
    "merged-022": {
        "harness_repository": "deepseek-ai/deepseek-harness",
        "harness_ref": "66491b05e3f05ad35bcdd4f6cd7ed26041d9e3db",
        "harness_version": "0.2.2-rc.1",
        "tui_repository": "ccch1mneyyy/dsh-TUI",
        "tui_ref": "e7336a62030064daa2e4593f0ec7311c9c362b71",
        "tui_version": "0.18.0",
    },
    # Published GitHub Latest at the time of that record, v0.19.0.
    # Not the unreleased merge above, and not the later v0.20.0 release.
    "released-019": {
        "harness_repository": "deepseek-ai/deepseek-harness",
        "harness_ref": "66491b05e3f05ad35bcdd4f6cd7ed26041d9e3db",
        "harness_version": "0.2.2-rc.1",
        "tui_repository": "ccch1mneyyy/dsh-TUI",
        "tui_ref": "224f847d02c2157f43862d2792cf9d7459222f4c",
        "tui_version": "0.19.0",
    },
    # Published GitHub Latest at the time of that record, v0.20.0.
    "released-020": {
        "harness_repository": "deepseek-ai/deepseek-harness",
        "harness_ref": "ddac96760b6edf8fa0fe17cbdcf0b512f4c12b2c",
        "harness_version": "0.2.2-rc.2",
        "tui_repository": "ccch1mneyyy/dsh-TUI",
        "tui_ref": "8958f08e3ba09a3db37d35c490d9589c114e7136",
        "tui_version": "0.20.0",
    },
    # Published GitHub Latest at the time of that record, v0.20.1.
    "released-021": {
        "harness_repository": "deepseek-ai/deepseek-harness",
        "harness_ref": "38a6a5c965aa99ab525161efb7cc5cf1fe62fced",
        "harness_version": "0.2.2-rc.3",
        "tui_repository": "ccch1mneyyy/dsh-TUI",
        "tui_ref": "9f3928c80da3c384eeae15a13159dcddb2475f54",
        "tui_version": "0.20.1",
    },
    # Published GitHub Latest v0.20.2 and the Harness line that commit names.
    "released-022": {
        "harness_repository": "deepseek-ai/deepseek-harness",
        "harness_ref": "9c2670d3bce5275e0d1610272958121af87787bb",
        "harness_version": "0.2.2-rc.5",
        "tui_repository": "ccch1mneyyy/dsh-TUI",
        "tui_ref": "55b33aea793f34e3cab48a5579f3e7595031e72e",
        "tui_version": "0.20.2",
    },
    # Published GitHub Latest v0.21.2 and the Harness line that commit names.
    "released-023": {
        "harness_repository": "deepseek-ai/deepseek-harness",
        "harness_ref": "bb6cdc38265d7e445b9ae6e18ff025cc918a9b87",
        "harness_version": "0.3.0-rc.1",
        "tui_repository": "ccch1mneyyy/dsh-TUI",
        "tui_ref": "3c94e1d92ef5f10190d27b93fb4bd2dc6665e811",
        "tui_version": "0.21.2",
    },
    # Published GitHub Latest v0.21.3 and the Harness line that commit names.
    "released-024": {
        "harness_repository": "deepseek-ai/deepseek-harness",
        "harness_ref": "3c8592f5417a5cb74e52832ac656260f3a3b58ee",
        "harness_version": "0.3.0-rc.2",
        "tui_repository": "ccch1mneyyy/dsh-TUI",
        "tui_ref": "6c1aaa8a280df5fa3b11d00245ea40f2767076a5",
        "tui_version": "0.21.3",
    },
    # Published GitHub Latest v0.21.4 and the Harness line that commit names.
    "released-025": {
        "harness_repository": "deepseek-ai/deepseek-harness",
        "harness_ref": "42235f1263a2e7bd2e07617d27f498dcbb77a261",
        "harness_version": "0.3.0-rc.5",
        "tui_repository": "ccch1mneyyy/dsh-TUI",
        "tui_ref": "e6502f69d8f4fcccd2775c00c8f7ad07b76313e8",
        "tui_version": "0.21.4",
    },
    # Published GitHub Latest v0.22.1 and the Harness line that commit names.
    "released-026": {
        "harness_repository": "deepseek-ai/deepseek-harness",
        "harness_ref": "a27af8b2726eccfcbdbffc1c79b5100248bb81bc",
        "harness_version": "0.4.0-rc.1",
        "tui_repository": "ccch1mneyyy/dsh-TUI",
        "tui_ref": "e16ced9341547e0b86fc311a2f73187ca36cafe6",
        "tui_version": "0.22.1",
    },
    # Published GitHub Latest v0.22.2 and the Harness line that commit names.
    "released-027": {
        "harness_repository": "deepseek-ai/deepseek-harness",
        "harness_ref": "29eacede0b60be1d4943f53ab40854d55a207ffd",
        "harness_version": "0.4.0-rc.2",
        "tui_repository": "ccch1mneyyy/dsh-TUI",
        "tui_ref": "8f7445c0172632c2f727988e6b74df259e6bc64c",
        "tui_version": "0.22.2",
    },
}


def selected_pair():
    name = os.environ.get("DSH_COMPAT_PAIR", "validated")
    if name not in PAIRS:
        raise SystemExit(f"unknown DSH_COMPAT_PAIR: {name!r}; choose one of {', '.join(PAIRS)}")
    return PAIRS[name].copy()


if __name__ == "__main__":
    for key, value in selected_pair().items():
        print(f"{key}={value}")
