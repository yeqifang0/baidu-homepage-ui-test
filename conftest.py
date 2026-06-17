"""
pytest 夹具配置
提供 WebDriver 的初始化和销毁
"""
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

# ChromeDriver 路径
CHROMEDRIVER_PATH = "/Users/a0726/Documents/自动化测试/chromedriver149"


def pytest_addoption(parser):
    """添加自定义命令行参数"""
    parser.addoption(
        "--headless",
        action="store_true",
        default=False,
        help="以无头模式运行浏览器"
    )


@pytest.fixture(scope="function")
def driver(request):
    """每个测试函数创建独立的 WebDriver 实例"""
    headless = request.config.getoption("--headless")

    chrome_options = Options()
    if headless:
        chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--lang=zh-CN")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])

    service = Service(CHROMEDRIVER_PATH)

    try:
        driver = webdriver.Chrome(service=service, options=chrome_options)
        driver.implicitly_wait(5)
        driver.maximize_window()
        logger.info("WebDriver 初始化成功")
    except Exception as e:
        logger.error(f"WebDriver 初始化失败: {e}")
        raise

    yield driver

    driver.quit()
    logger.info("WebDriver 已关闭")


@pytest.fixture(scope="function")
def baidu_home(driver):
    """打开百度首页并返回页面对象"""
    from baidu_home_page import BaiduHomePage
    page = BaiduHomePage(driver)
    page.open()
    logger.info(f"已打开百度首页: {page.get_page_title()}")
    return page
