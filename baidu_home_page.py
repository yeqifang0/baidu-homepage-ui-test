"""
百度首页 Page Object Model
封装页面元素定位、操作和校验方法
"""
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import logging

logger = logging.getLogger(__name__)


class BaiduHomePage:
    """百度首页页面对象"""

    LOCATOR_MAP = {
        "id": By.ID, "xpath": By.XPATH, "name": By.NAME,
        "class_name": By.CLASS_NAME, "tag_name": By.TAG_NAME,
        "css_selector": By.CSS_SELECTOR, "link_text": By.LINK_TEXT,
        "partial_link": By.PARTIAL_LINK_TEXT,
    }

    URL = "https://www.baidu.com"

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    def open(self):
        self.driver.get(self.URL)
        return self

    def get_page_title(self):
        return self.driver.title

    def get_current_url(self):
        return self.driver.current_url

    def _resolve(self, locator_dict):
        by = self.LOCATOR_MAP.get(locator_dict["by"])
        if not by:
            raise ValueError(f"unsupported locator: {locator_dict['by']}")
        return by, locator_dict["value"]

    def _find(self, locator_dict, required=True):
        by, val = self._resolve(locator_dict)
        try:
            return self.wait.until(EC.presence_of_element_located((by, val)))
        except TimeoutException:
            if required:
                raise AssertionError(f"element not found: {locator_dict}")
            return None

    def _find_all(self, locator_dict):
        by, val = self._resolve(locator_dict)
        try:
            return self.wait.until(EC.presence_of_all_elements_located((by, val)))
        except TimeoutException:
            return []

    def _wait_clickable(self, locator_dict):
        by, val = self._resolve(locator_dict)
        return self.wait.until(EC.element_to_be_clickable((by, val)))

    def element_exists(self, locator_dict):
        try:
            self._find(locator_dict)
            return True
        except AssertionError:
            return False

    def get_text(self, locator_dict):
        return self._find(locator_dict).text.strip()

    def get_attr(self, locator_dict, attr):
        return self._find(locator_dict).get_attribute(attr)

    def get_count(self, locator_dict):
        return len(self._find_all(locator_dict))

    def input_text(self, locator_dict, text):
        el = self._wait_clickable(locator_dict)
        el.clear()
        el.send_keys(text)
        return self

    def clear_text(self, locator_dict):
        self._find(locator_dict).clear()
        return self

    def click(self, locator_dict):
        self._wait_clickable(locator_dict).click()
        return self

    def click_and_check_url(self, locator_dict, expected_part):
        el = self._wait_clickable(locator_dict)
        href = el.get_attribute("href")
        el.click()
        self.wait.until(lambda d: d.current_url != self.URL)
        return expected_part in self.get_current_url() or expected_part in href

    def search(self, keyword, input_loc, submit_loc):
        self.input_text(input_loc, keyword)
        self.click(submit_loc)
        self.wait.until(lambda d: "wd=" in d.current_url or keyword in d.current_url)
        return True

    def get_search_results(self):
        els = self.driver.find_elements(By.XPATH, "//h3/a")
        return [e.text.strip() for e in els if e.text.strip()]

    def refresh_hot_search(self, refresh_loc, content_loc):
        old = set(e.text.strip() for e in self._find_all(content_loc)[:3])
        self.click(refresh_loc)
        import time; time.sleep(0.5)
        new = set(e.text.strip() for e in self._find_all(content_loc)[:3])
        return old != new


class ActionHandler:
    """执行器：将 action 字符串映射到具体校验"""

    def __init__(self, page: BaiduHomePage):
        self.page = page

    def execute(self, case: dict) -> dict:
        action = case["action"]
        loc = case.get("locator")
        exp = case.get("expected")
        td = case.get("test_data", {})
        attr = case.get("attribute")
        sub_loc = case.get("submit_locator")
        wait_loc = case.get("wait_locator")

        m = {
            "check_title": self._check_title,
            "check_element_exists": self._check_exists,
            "check_text": self._check_text,
            "check_link_text": self._check_link_text,
            "check_link_href": self._check_href,
            "check_attribute_not_empty": self._check_attr_not_empty,
            "check_count_at_least": self._check_count,
            "input_and_verify": self._input_verify,
            "clear_and_verify": self._clear_verify,
            "click_and_check_refresh": self._refresh,
            "search_and_verify_results": self._search,
            "search_and_verify_url": self._search_url,
            "click_and_verify_url_contains": self._click_url,
        }
        handler = m.get(action)
        if not handler:
            return {"status": "ERROR", "message": f"unknown action: {action}"}

        try:
            return handler(loc, exp, td, attr, sub_loc, wait_loc)
        except (AssertionError, TimeoutException) as e:
            return {"status": "FAIL", "message": str(e)}
        except Exception as e:
            return {"status": "ERROR", "message": f"{type(e).__name__}: {e}"}

    def _check_title(self, loc, exp, td, attr, sub_loc, wait_loc):
        t = self.page.get_page_title()
        assert t == exp, f"title: expect {exp!r}, actual {t!r}"
        return {"status": "PASS", "actual": t}

    def _check_exists(self, loc, exp, td, attr, sub_loc, wait_loc):
        ok = self.page.element_exists(loc)
        assert ok == exp, f"element exists: expect {exp}, actual {ok}"
        return {"status": "PASS", "actual": ok}

    def _check_text(self, loc, exp, td, attr, sub_loc, wait_loc):
        t = self.page.get_text(loc)
        assert exp in t, f"text: expect {exp!r} in {t!r}"
        return {"status": "PASS", "actual": t}

    def _check_link_text(self, loc, exp, td, attr, sub_loc, wait_loc):
        t = self.page.get_text(loc)
        assert exp in t, f"link text: expect {exp!r}, actual {t!r}"
        return {"status": "PASS", "actual": t}

    def _check_attr_not_empty(self, loc, exp, td, attr, sub_loc, wait_loc):
        v = self.page.get_attr(loc, attr)
        assert v and v.strip(), f"attr {attr!r} is empty"
        return {"status": "PASS", "actual": v}

    def _check_count(self, loc, exp, td, attr, sub_loc, wait_loc):
        n = self.page.get_count(loc)
        assert n >= exp, f"count: expect >= {exp}, actual {n}"
        return {"status": "PASS", "actual": n}

    def _input_verify(self, loc, exp, td, attr, sub_loc, wait_loc):
        text = td.get("input_text", "")
        self.page.input_text(loc, text)
        actual = self.page.get_attr(loc, "value")
        assert actual == exp, f"input: expect {exp!r}, actual {actual!r}"
        return {"status": "PASS", "actual": actual}

    def _clear_verify(self, loc, exp, td, attr, sub_loc, wait_loc):
        self.page.clear_text(loc)
        actual = self.page.get_attr(loc, "value")
        assert actual == exp, f"clear: expect {exp!r}, actual {actual!r}"
        return {"status": "PASS", "actual": actual}

    def _refresh(self, loc, exp, td, attr, sub_loc, wait_loc):
        if not wait_loc:
            return {"status": "ERROR", "message": "missing wait_locator"}
        ok = self.page.refresh_hot_search(loc, wait_loc)
        assert ok == exp, f"refresh: expect {exp}, actual {ok}"
        return {"status": "PASS", "actual": ok}

    def _search(self, loc, exp, td, attr, sub_loc, wait_loc):
        kw = td.get("input_text", "")
        self.page.search(kw, loc, sub_loc)
        r = self.page.get_search_results()
        assert len(r) > 0, "no search results"
        return {"status": "PASS", "actual": f"{len(r)} results"}

    def _click_url(self, loc, exp, td, attr, sub_loc, wait_loc):
        ok = self.page.click_and_check_url(loc, exp)
        assert ok, f"url check failed: expect contains {exp!r}"
        return {"status": "PASS", "actual": self.page.get_current_url()}
    def _check_href(self, loc, exp, td, attr, sub_loc, wait_loc):
        href = self.page.get_attr(loc, "href")
        assert exp in href, "href: expect contains {}, actual {}".format(exp, href)
        return {"status": "PASS", "actual": href}

    def _search_url(self, loc, exp, td, attr, sub_loc, wait_loc):
        kw = td.get("input_text", "")
        self.page.search(kw, loc, sub_loc)
        url = self.page.get_current_url()
        assert kw in url or "wd=" in url, "URL does not contain keyword: {}".format(url)
        return {"status": "PASS", "actual": url}
