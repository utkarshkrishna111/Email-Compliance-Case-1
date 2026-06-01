"""
main.py
-------
Entry point for the Email Compliance AI Agent application.

Usage:
    python main.py                          # Start the API server (default)
    python main.py --file path/to/email.pdf # Analyse a single file from CLI
    python main.py --server                 # Explicitly start API server
    python main.py --help                   # Show help

The API server listens on http://localhost:5050 and is consumed by
the HTML dashboard (ui/dashboard.html).
"""

import argparse
import json
import logging
import sys
from pathlib import Path

from dotenv import load_dotenv

# -------------------------------------------------------------------
# Bootstrap
# -------------------------------------------------------------------

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s – %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("main")

# Add project root to path so `src.*` imports resolve from anywhere
sys.path.insert(0, str(Path(__file__).parent))


# -------------------------------------------------------------------
# CLI pipeline
# -------------------------------------------------------------------

def run_pipeline(file_path: str) -> None:
    """
    Run the full compliance pipeline on a single file and print results.
    """
    from src.compliance_agent import ComplianceAgent
    from src.config_loader import load_config
    from src.email_reader import load_emails
    from src.guardrails import ComplianceVerifier, GuardrailValidator
    from src.scoring_engine import ScoringEngine
    from src.storage import ResultsStorage

    logger.info("═" * 60)
    logger.info("  Email Compliance AI Agent")
    logger.info("═" * 60)

    # Load config
    config = load_config()
    logger.info("Configuration loaded.")

    # Read emails
    logger.info("Reading emails from: %s", file_path)
    emails = load_emails(file_path)
    logger.info("Found %d email(s).", len(emails))

    # Analyse
    logger.info("Running AI compliance analysis …")
    agent    = ComplianceAgent()
    findings = agent.analyse_batch(emails)

    # Validate & verify
    validator = GuardrailValidator(config)
    verifier  = ComplianceVerifier()
    scored_findings = []
    scorer = ScoringEngine(config)

    for finding, email in zip(findings, emails):
        is_valid, issues = validator.validate(finding, email)
        finding["guardrail_passed"] = is_valid
        finding["guardrail_issues"] = issues
        if not is_valid:
            logger.warning("Guardrail issues for %s: %s", finding["id"], issues)

        finding = verifier.verify(finding, email)
        finding = scorer.score(finding)
        scored_findings.append(finding)

    # Store
    storage  = ResultsStorage()
    out_path = storage.save(scored_findings)

    # Print summary
    print("\n" + "═" * 60)
    print("  COMPLIANCE ANALYSIS SUMMARY")
    print("═" * 60)
    non_compliant = [f for f in scored_findings if not f.get("is_compliant", True)]
    print(f"  Total emails analysed : {len(scored_findings)}")
    print(f"  Non-compliant         : {len(non_compliant)}")
    print(f"  Results saved to      : {out_path}")
    print("─" * 60)
    for f in scored_findings:
        status = "⚠  NON-COMPLIANT" if not f.get("is_compliant", True) else "✓  COMPLIANT"
        print(f"  [{f['priority_band']:10s}] {status} | {f.get('subject','(no subject)')[:50]}")
        if f.get("categories"):
            print(f"               Categories : {', '.join(f['categories'])}")
        print(f"               Score      : {f.get('priority_score', 0)}/100  Alert: {f.get('alert_level','NONE')}")
        print()
    print("═" * 60)


# -------------------------------------------------------------------
# Server mode
# -------------------------------------------------------------------

def run_server() -> None:
    """Start the Flask API server."""
    from src.api_server import app

    logger.info("Starting Email Compliance API server on http://localhost:5050")
    logger.info("Open ui/dashboard.html in your browser to use the GUI.")
    app.run(host="0.0.0.0", port=5050, debug=False)


# -------------------------------------------------------------------
# Argument parsing
# -------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Email Compliance AI Agent",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                              # Start web API server
  python main.py --server                     # Same as above
  python main.py --file emails.pdf            # Analyse file from CLI
  python main.py --file emails.xlsx           # Analyse Excel file
        """,
    )
    parser.add_argument(
        "--file",
        type=str,
        help="Path to a PDF or Excel file containing emails to analyse (CLI mode)",
    )
    parser.add_argument(
        "--server",
        action="store_true",
        default=False,
        help="Start the API server (default behaviour when --file is not given)",
    )

    args = parser.parse_args()

    if args.file:
        run_pipeline(args.file)
    else:
        run_server()


if __name__ == "__main__":
    main()
