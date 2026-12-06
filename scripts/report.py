"""Create the Canvas report from a successful GitHub Actions deployment."""
import argparse
import os
from pathlib import Path
from datetime import datetime, timezone
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Preformatted
from reportlab.lib.pagesizes import letter

ROOT = Path(__file__).resolve().parents[1]


def read_log(name):
    return (ROOT / "evidence" / (name + ".log")).read_text().strip()


def generate(preview=False):
    members = (ROOT / "student.txt").read_text().strip()
    if not members:
        raise ValueError("Add group member names to student.txt before running.")
    if preview:
        repo = run = commit = trigger = timestamp = "Pending actual GitHub run"
        build = apply = runtime = tests = "Pending successful deployment. No live evidence collected yet."
    else:
        server = os.environ["GITHUB_SERVER_URL"]
        repo = f'{server}/{os.environ["GITHUB_REPOSITORY"]}'
        run = f'{repo}/actions/runs/{os.environ["GITHUB_RUN_ID"]}'
        commit = os.environ["GITHUB_SHA"]
        trigger = os.environ["GITHUB_EVENT_NAME"]
        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        build = read_log("build")
        apply_log = read_log("apply")
        resources = read_log("resources")
        outputs = read_log("outputs")
        runtime = read_log("runtime")
        tests_log = read_log("tests")
        summary = [line for line in apply_log.splitlines() if "Apply complete!" in line]
        if not summary or not all(x in resources.splitlines() for x in ("docker_container.app", "docker_network.app")):
            raise ValueError("Terraform deployment evidence is incomplete.")
        if "Runtime verification passed." not in runtime or "(running)" not in runtime:
            raise ValueError("Docker runtime evidence is incomplete.")
        if "Ran 3 tests" not in tests_log or tests_log.splitlines()[-1] != "OK":
            raise ValueError("Application test evidence is incomplete.")
        apply = "\n".join(summary + ["", "Terraform state list:", resources, "", "Terraform outputs:", outputs])
        tests = "\n".join(line for line in tests_log.splitlines() if line.startswith("Ran ") or line == "OK")

    output = ROOT / "submission" / ("CI_CD_Report_PREVIEW.pdf" if preview else "CI_CD_Project_Report.pdf")
    output.parent.mkdir(exist_ok=True)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="ReportTitle", fontName="Helvetica-Bold", fontSize=17, leading=22, alignment=TA_CENTER, spaceAfter=10))
    styles.add(ParagraphStyle(name="ReportSub", fontName="Helvetica", fontSize=11, leading=15, alignment=TA_CENTER, spaceAfter=14))
    styles.add(ParagraphStyle(name="Section", fontName="Helvetica-Bold", fontSize=12, leading=16, spaceBefore=12, spaceAfter=6))
    styles.add(ParagraphStyle(name="BodyReport", fontName="Helvetica", fontSize=11, leading=15, spaceAfter=6, splitLongWords=True))
    styles.add(ParagraphStyle(name="Evidence", fontName="Courier", fontSize=8.7, leading=12, leftIndent=8, rightIndent=8, backColor=colors.HexColor("#f1f1f1"), borderPadding=7, spaceBefore=4, spaceAfter=8))
    story = []

    def p(s, style="BodyReport"):
        story.append(Paragraph(s, styles[style]))

    def heading(s):
        p(s, "Section")

    def code(s):
        story.append(Preformatted(s, styles["Evidence"], maxLineLength=90))

    def link(value):
        return escape(value) if preview else f'<link href="{escape(value)}" color="#174d77">{escape(value)}</link>'

    p("CI/CD Pipeline Integration Project", "ReportTitle")
    p("University of South Florida", "ReportSub")
    if preview:
        p("<b>PREVIEW ONLY - do not submit. Real deployment evidence is pending.</b>")
    heading("1. Group Members")
    p(escape(members).replace("\n", "<br/>"))
    heading("2. GitHub Repository")
    p(link(repo))
    p("The repository contains the Python application, HTML page, Dockerfile, Terraform configuration, tests, README and GitHub Actions workflow.")
    heading("3. Deployment Setup")
    p("I chose Option A (Docker). My application is a simple Campus Status web page with a health endpoint. GitHub Actions uses an Ubuntu 24.04 hosted runner and connects Terraform to the Docker daemon on that same machine using the Unix socket. This allows the image to be built and deployed within one workflow without needing AWS credentials or an external image registry.")
    p("Terraform uses the kreuzwerker/docker provider to create a Docker network and deploy the container from the image built by GitHub Actions. The application uses port 8080 and is available at http://127.0.0.1:8080 while the job is running. Since the runner is temporary, the deployment is verified before the job ends rather than left online permanently.")
    heading("4. Verification Evidence")
    p(f"<b>Workflow run:</b> {link(run)}")
    p(f"<b>Trigger:</b> {escape(trigger)}<br/><b>Commit:</b> {escape(commit)}<br/><b>Evidence collected:</b> {escape(timestamp)}")
    p("The workflow is configured to run automatically on a push and can also be started manually. The run link provides the full GitHub Actions status and individual step logs.")
    story.append(PageBreak())
    heading("4.1 Application Tests and Docker Build")
    p("The workflow checks out the repository, tests the homepage, health endpoint and invalid route, and builds a customized Docker image containing the application code.")
    code(tests + "\n\n" + build)
    heading("4.2 Terraform Deployment")
    p("After building the image, GitHub Actions initializes and validates Terraform, creates a plan, and executes terraform apply. The following output identifies the deployed infrastructure.")
    code(apply)
    heading("4.3 Docker Runtime Verification")
    p("After deployment, the workflow checks the container state, confirms the network and published port, and makes HTTP requests to the running application.")
    code(runtime)
    heading("5. Conclusion")
    if preview:
        p("The project is designed to integrate GitHub, GitHub Actions, Terraform and Docker in one automated pipeline. The final conclusion will be based on the actual workflow results.")
    else:
        p("The application tests, Docker build, Terraform deployment and runtime checks completed in the workflow. This shows how GitHub Actions can automate the process of building and deploying an application and verifying that it works after deployment. The linked run provides the overall workflow status.")
    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 9)
        canvas.setFillColor(colors.grey)
        canvas.drawString(54, 32, "CI/CD Pipeline Integration Project")
        canvas.drawRightString(558, 32, f"Page {doc.page}")
        canvas.restoreState()
    doc = SimpleDocTemplate(str(output), pagesize=letter, rightMargin=54, leftMargin=54, topMargin=44, bottomMargin=48, title="CI/CD Pipeline Integration Project", author=members.replace("\n", ", "))
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true", help="Create a clearly labeled draft without deployment evidence.")
    generate(parser.parse_args().preview)
