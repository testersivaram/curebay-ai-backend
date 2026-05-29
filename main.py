from fastapi import FastAPI
from pydantic import BaseModel
from playwright.sync_api import sync_playwright

app = FastAPI()

class TestRequest(BaseModel):
    steps: list[str]

def execute_steps(steps):
    logs = []
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        for step in steps:
            step = step.lower()

            try:
                if step.startswith("open"):
                    url = step.split("open ")[1]
                    page.goto(url)
                    logs.append(f"Opened {url}")

                elif step.startswith("click"):
                    text = step.replace("click ", "")
                    page.locator(f"text={text}").first.click()
                    logs.append(f"Clicked {text}")

                else:
                    logs.append(f"Unknown step: {step}")

            except Exception as e:
                logs.append(f"Error: {str(e)}")

        browser.close()

    return logs

@app.post("/run-test")
def run_test(request: TestRequest):
    return {"logs": execute_steps(request.steps)}
