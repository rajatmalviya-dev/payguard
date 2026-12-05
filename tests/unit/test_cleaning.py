import pytest

from payguard.cleaning import clean_pci_text, normalize_text


def test_normalize_whitespace() -> None:
    assert normalize_text("  Hello   world\r\n\r\n\r\n Next ") == ("Hello world\n\nNext")


@pytest.mark.parametrize(
    "footer",
    [
        "©2006 - 2024 PCI Security Standards Council, LLC. All Rights Reserved. Page 42",
        "© 2006 - 2024 PCI Security Standards Council, LLC. All rights reserved. Page 42",
        "© 2006 \u2013 2024 PCI Security Standards Council, LLC. "
        "All rights reserved. Page 42 of 397",
    ],
)
def test_remove_known_footer(footer: str) -> None:
    text = f"{footer}\nImportant policy requirement."

    assert clean_pci_text(text) == "Important policy requirement."


def test_remove_repeated_title() -> None:
    text = (
        "Payment Card Industry Data Security Standard: "
        "Requirements and Testing Procedures, v4.0.1 June 2024\n"
        "Important policy requirement."
    )

    assert clean_pci_text(text) == "Important policy requirement."


@pytest.mark.parametrize(
    "text",
    [
        "Applicability Notes",
        "Customized Approach Objective",
        "Defined Approach Requirements",
        "Requirements and Testing Procedures Guidance",
        "This requirement applies only to service providers.",
    ],
)
def test_preserve_meaningful_content(text: str) -> None:
    assert clean_pci_text(text) == text


def test_preserve_partial_title_match() -> None:
    text = (
        "Refer to Payment Card Industry Data Security Standard: "
        "Requirements and Testing Procedures, v4.0.1 June 2024 "
        "for further guidance."
    )

    assert clean_pci_text(text) == text


@pytest.mark.parametrize(
    "page_label",
    ["i", "ii", "iii", "iv", "IX"],
)
def test_remove_roman_numeral_footer(
    page_label: str,
) -> None:
    footer = (
        f"©2006 - 2024 PCI Security Standards Council, LLC. All Rights Reserved. Page {page_label}"
    )

    text = f"{footer}\nImportant policy content."

    assert clean_pci_text(text) == "Important policy content."


@pytest.mark.parametrize(
    "marker",
    [
        "(continued)",
        "(continued on next page)",
        "(Continued)",
    ],
)
def test_remove_standalone_continuation_marker(
    marker: str,
) -> None:
    text = f"Important policy content.\n{marker}"

    assert clean_pci_text(text) == "Important policy content."


def test_preserve_meaningful_continuation_text() -> None:
    text = "The service continued operating during review."

    assert clean_pci_text(text) == text


@pytest.mark.parametrize("page_number", [3, 4])
def test_normalize_contents_dot_leaders(
    page_number: int,
) -> None:
    text = "Example section " + "." * 150 + " 42"

    assert (
        clean_pci_text(
            text,
            page_number=page_number,
        )
        == "Example section - 42"
    )


def test_preserve_dot_leaders_outside_contents() -> None:
    text = "Example content .......... 42"

    assert (
        clean_pci_text(
            text,
            page_number=50,
        )
        == text
    )


def test_preserve_dots_without_page_reference() -> None:
    text = "Example content .........."

    assert (
        clean_pci_text(
            text,
            page_number=3,
        )
        == text
    )


def test_preserve_short_ellipsis() -> None:
    text = "Example ... 42"

    assert (
        clean_pci_text(
            text,
            page_number=3,
        )
        == text
    )
