import os
from uuid import uuid4

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from pages.login_page import LoginPage
from pages.registration_page import RegistrationPage

BASE_URL = os.environ.get("BASE_URL", "http://localhost:8080")


def test_homepage_loads(driver):
    driver.get(BASE_URL)
    header = WebDriverWait(driver, 15).until(
        EC.visibility_of_element_located((By.TAG_NAME, "header")))
    assert "Plot" in header.text


def test_api_responds_through_frontend(driver):
    driver.get(BASE_URL)
    status, listings = driver.execute_script("""
        return fetch('/api/listings').then(async response =>
            [response.status, await response.json()]);
    """)
    assert status == 200
    assert isinstance(listings, list)


def test_register_then_login(driver):
    stamp = uuid4().hex[:12]
    email = f"buyer{stamp}@example.com"
    password = "TestPass123!"

    register = RegistrationPage(driver)
    driver.get(f"{BASE_URL}/sign-up")
    register.select_role("buyer")
    register.fill_form(f"buyer{stamp}", email, password)
    register.submit()
    register.wait.until(EC.url_contains("/sign-in"))

    login = LoginPage(driver)
    login.select_role("buyer")
    login.login(email, password)
    login.wait.until(EC.url_to_be(f"{BASE_URL}/"))
    assert driver.get_cookie("access_token")["httpOnly"]
    login.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, 'header img[alt="profile"]')))


def test_navigation_to_about(driver):
    driver.get(BASE_URL)
    WebDriverWait(driver, 15).until(
        EC.element_to_be_clickable((By.LINK_TEXT, "About"))).click()
    WebDriverWait(driver, 10).until(EC.url_contains("/about"))
