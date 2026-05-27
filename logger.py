import logging
# # ---------- 日志配置 ----------
# # DEBUG 10 logger.debug() 开发调试细节，如变量值、函数进入/退出。生产环境一般不开启，否则日志过多。
# # INFO 20 logger.info() 正常业务流程，如“用户创建成功”“订单已支付”。用于追踪业务动态。
# # WARNING 30 logger.warning() 潜在问题，如“磁盘使用率80%”“用户名已存在（但仍继续）”。不立即影响功能，但需关注。
# # ERROR 40 logger.error() 错误事件，如“数据库连接失败”“第三方接口返回500”。功能受损但程序还能运行。
# # CRITICAL 50 logger.critical() 严重故障，如“系统即将崩溃”“核心模块无法加载”。需要立即人工介入
# # ---------- 日志配置 ----------
logging.basicConfig(
    level=logging.INFO, # 开发时用 DEBUG，交付时改成 WARNING
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("app.log"),   # 输出到文件
        logging.StreamHandler()           # 同时输出到控制台
    ]
)
logger = logging.getLogger("rbac")
# 配置日志格式和级别

# from logger import logger

# 然后在需要的地方用
# logger.debug(f"查询结果: {existing}")
# logger.info("管理员账号已创建")
# logger.error(f"数据库连接失败: {e}")

