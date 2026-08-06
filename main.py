import os
import json
import time
import base64
import string
import random
import requests

from datetime import datetime
from typing import Dict, Any, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed


def get_login_qrcode(save_dir="qrcodes"):
    """
    获取登录二维码并保存到指定文件夹

    Args:
        save_dir: 保存二维码的文件夹路径，默认为 "qrcodes"

    Returns:
        dict: 包含二维码文件路径、token、时间戳等信息的字典
              {
                  "success": bool,
                  "file_path": str,  # 保存的文件路径
                  "token": str,      # 会话token
                  "timestamp": str,  # 时间戳
                  "qr_stream": str,  # 原始base64数据
                  "message": str     # 返回信息
              }
    """
    url = "https://elearningbluese.e-chinalife.com/els/learner-student/api/learner/scanLogin/queryQrCode.serv"

    headers = {
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6",
        "Cache-Control": "no-cache",
        "Connection": "keep-alive",
        "Content-Type": "application/json",
        "Origin": "https://elearningbluefe.e-chinalife.com",
        "Pragma": "no-cache",
        "Referer": "https://elearningbluefe.e-chinalife.com/",
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-site",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36 Edg/151.0.0.0",
        "eplatform": "elsWeb",
        "sec-ch-ua": '"Not=A?Brand";v="99", "Microsoft Edge";v="151", "Chromium";v="151"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Windows"',
        "system": "els",
        "system-active": ""
    }

    try:
        # 发送请求
        response = requests.post(url, headers=headers, json={}, timeout=10)
        response.raise_for_status()

        # 解析响应
        result = response.json()

        # 检查是否成功
        if result.get("code") != 0:
            return {
                "success": False,
                "message": result.get("msg", "请求失败"),
                "token": None,
                "file_path": None,
                "timestamp": None,
                "qr_stream": None
            }

        # 获取数据
        data = result.get("data", {})
        qr_stream = data.get("qrStream")
        token = data.get("token")
        msg = result.get("msg", "操作成功")

        if not qr_stream:
            return {
                "success": False,
                "message": "未获取到二维码数据",
                "token": token,
                "file_path": None,
                "timestamp": None,
                "qr_stream": None
            }

        # 生成时间戳文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
        filename = f"qrcode_{timestamp}.png"

        # 创建保存目录
        os.makedirs(save_dir, exist_ok=True)
        file_path = os.path.join(save_dir, filename)

        # 解码base64并保存为图片
        qr_data = base64.b64decode(qr_stream)
        with open(file_path, "wb") as f:
            f.write(qr_data)

        return {
            "success": True,
            "message": msg,
            "token": token,
            "file_path": file_path,
            "timestamp": timestamp,
            "qr_stream": qr_stream
        }

    except requests.exceptions.RequestException as e:
        return {
            "success": False,
            "message": f"网络请求失败: {str(e)}",
            "token": None,
            "file_path": None,
            "timestamp": None,
            "qr_stream": None
        }
    except json.JSONDecodeError as e:
        return {
            "success": False,
            "message": f"响应解析失败: {str(e)}",
            "token": None,
            "file_path": None,
            "timestamp": None,
            "qr_stream": None
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"未知错误: {str(e)}",
            "token": None,
            "file_path": None,
            "timestamp": None,
            "qr_stream": None
        }


def query_qrcode_status(token: str) -> Dict[str, Any]:
    """
    查询二维码扫码状态

    Args:
        token: 从获取二维码接口返回的token

    Returns:
        dict: 状态查询结果
            {
                "success": bool,        # 请求是否成功
                "message": str,         # 响应消息
                "code": int,            # 状态码
                "status_type": str,     # 状态类型: 'waiting', 'scanned', 'scanned_waiting', 'logined', 'expired', 'unknown'
                "is_scanned": bool,     # 是否已扫码
                "is_waiting_confirm": bool, # 是否已扫码等待确认（1102状态）
                "is_expired": bool,     # 是否已失效
                "is_logined": bool,     # 是否已登录成功
                "login_token": str,     # 登录成功后的token（如果有）
                "raw_data": dict        # 原始响应数据
            }
    """
    url = f"https://elearningbluese.e-chinalife.com/els/learner-student/api/learner/scanLogin/queryQrCodeStatus.serv?lgToken={token}"

    headers = {
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6",
        "Cache-Control": "no-cache",
        "Connection": "keep-alive",
        "Content-Length": "0",
        "Origin": "https://elearningbluefe.e-chinalife.com",
        "Pragma": "no-cache",
        "Referer": "https://elearningbluefe.e-chinalife.com/",
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-site",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36 Edg/151.0.0.0",
        "eplatform": "elsWeb",
        "sec-ch-ua": '"Not=A?Brand";v="99", "Microsoft Edge";v="151", "Chromium";v="151"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Windows"',
        "system": "els",
        "system-active": ""
    }

    try:
        response = requests.post(url, headers=headers, timeout=10)
        response.raise_for_status()

        result = response.json()
        data = result.get("data", {})

        # 解析状态
        status_code = data.get("code", 0)
        message = data.get("message", "")

        # 判断各种状态
        is_scanned = False
        is_waiting_confirm = False
        is_expired = False
        is_logined = False
        login_token = None
        status_type = "unknown"

        # 根据状态码判断
        if status_code == 200 and data.get("data"):
            # 登录成功
            is_logined = True
            is_scanned = True
            status_type = "logined"
            login_data = data.get("data", {})
            login_token = login_data.get("token")
        elif status_code == 1001:
            # 未扫描
            is_scanned = False
            is_expired = False
            status_type = "waiting"
        elif status_code == 1102:
            # 扫描成功，等待确认登录
            is_scanned = True
            is_waiting_confirm = True
            status_type = "scanned_waiting"
        elif status_code == 1004:
            # 二维码已失效
            is_scanned = False
            is_expired = True
            status_type = "expired"
        elif status_code == 1002:
            # 其他可能的扫码状态
            is_scanned = True
            status_type = "scanned"

        return {
            "success": True,
            "message": message,
            "code": status_code,
            "status_type": status_type,
            "is_scanned": is_scanned,
            "is_waiting_confirm": is_waiting_confirm,
            "is_expired": is_expired,
            "is_logined": is_logined,
            "login_token": login_token,
            "raw_data": data
        }

    except Exception as e:
        return {
            "success": False,
            "message": f"查询状态失败: {str(e)}",
            "code": -1,
            "status_type": "unknown",
            "is_scanned": False,
            "is_waiting_confirm": False,
            "is_expired": False,
            "is_logined": False,
            "login_token": None,
            "raw_data": None
        }


def wait_for_login(token: str, max_wait_time: int = 60, check_interval: float = 0.5):
    """
    等待用户扫码登录

    Args:
        token: 二维码token
        max_wait_time: 最大等待时间（秒），默认60秒
        check_interval: 检查间隔（秒），默认0.5秒

    Returns:
        dict: 登录结果
            {
                "success": bool,
                "message": str,
                "login_token": str,    # 登录成功后的token
                "elapsed_time": float  # 等待耗时（秒）
            }
    """
    start_time = time.time()
    elapsed_time = 0
    last_status = None

    print(f"⏳ 请扫描二维码登录... (等待时间: {max_wait_time}秒)")

    while elapsed_time < max_wait_time:
        result = query_qrcode_status(token)

        if not result["success"]:
            print(f"❌ 查询状态失败: {result['message']}")
            time.sleep(check_interval)
            elapsed_time = time.time() - start_time
            continue

        # 检查是否已失效
        if result["is_expired"]:
            return {
                "success": False,
                "message": "二维码已失效，请重新获取",
                "login_token": None,
                "elapsed_time": float(elapsed_time)
            }

        # 检查是否已登录成功
        if result["is_logined"]:
            return {
                "success": True,
                "message": "登录成功",
                "login_token": result["login_token"],
                "elapsed_time": float(elapsed_time)
            }

        # 根据状态显示不同信息
        current_status = result["status_type"]

        # 只在状态变化时打印，避免刷屏
        if current_status != last_status:
            if current_status == "waiting":
                print(f"⏳ 等待扫码... (已等待 {float(elapsed_time)}秒)")
            elif current_status == "scanned_waiting":
                print(f"📱 已扫描，等待确认登录...")
            elif current_status == "scanned":
                print(f"📱 已扫描，正在处理...")
            last_status = current_status
        else:
            # 状态未变化，显示进度
            if current_status == "waiting":
                print(f"⏳ 等待扫码... (已等待 {float(elapsed_time)}秒)")
            elif current_status == "scanned_waiting":
                # 已扫码等待确认状态，显示等待时间
                print(f"📱 等待确认登录... (已等待 {float(elapsed_time)}秒)")

        time.sleep(check_interval)
        elapsed_time = time.time() - start_time

    return {
        "success": False,
        "message": f"等待超时 ({max_wait_time}秒)，请重新获取二维码",
        "login_token": None,
        "elapsed_time": float(elapsed_time)
    }


def login_with_qrcode(save_dir="qrcodes"):
    """
    完整的二维码登录流程：获取二维码 -> 等待扫码 -> 返回登录结果

    Args:
        save_dir: 保存二维码的文件夹路径

    Returns:
        dict: 登录结果
    """
    print("=" * 50)
    print("📱 开始二维码登录流程")
    print("=" * 50)

    # 1. 获取二维码
    print("\n🔄 正在获取二维码...")
    qr_result = get_login_qrcode(save_dir)

    if not qr_result["success"]:
        print(f"❌ 获取二维码失败: {qr_result['message']}")
        return {
            "success": False,
            "message": qr_result["message"],
            "login_token": None,
            "qr_file_path": None
        }

    print(f"✅ 二维码获取成功!")
    print(f"📁 二维码保存路径: {qr_result['file_path']}")
    print(f"🔑 Token: {qr_result['token']}")

    # 2. 等待扫码登录
    login_result = wait_for_login(
        token=qr_result["token"],
    )

    # 3. 返回结果
    return {
        "success": login_result["success"],
        "message": login_result["message"],
        "login_token": login_result.get("login_token"),
        "qr_file_path": qr_result["file_path"],
        "qr_token": qr_result["token"],
        "elapsed_time": login_result.get("elapsed_time", 0)
    }


def login_with_token(token: str) -> Dict[str, Any]:
    """
    使用已有的token直接登录

    Args:
        token: 用户登录token

    Returns:
        dict: 登录结果
    """
    print("=" * 50)
    print("🔑 使用Token直接登录")
    print("=" * 50)

    # 验证token是否有效 - 尝试获取课程列表验证
    test_column_id = "28642091287"
    test_result = get_offering_list_with_retry(
        test_column_id, token, page_num=1, page_size=1)

    if test_result["success"]:
        print(f"✅ Token验证成功!")
        print(f"🔑 登录Token: {token}")
        return {
            "success": True,
            "message": "Token验证成功",
            "login_token": token,
            "qr_file_path": None,
            "qr_token": None,
            "elapsed_time": 0
        }
    else:
        print(f"❌ Token验证失败: {test_result.get('message', '无效的Token')}")
        return {
            "success": False,
            "message": f"Token验证失败: {test_result.get('message', '无效的Token')}",
            "login_token": None,
            "qr_file_path": None,
            "qr_token": None,
            "elapsed_time": 0
        }


def uuid():
    # 1. 初始化数组和字符集
    e = [''] * 36
    t = "0123456789abcdef"

    # 2. 填充随机十六进制字符
    for r in range(36):
        e[r] = t[random.randint(0, 15)]  # 等价于 Math.floor(16 * Math.random())

    # 3. 设置版本号（UUID v4 固定为 4）
    e[14] = "4"

    # 4. 设置变体（RFC 4122 规定为 8/9/a/b）
    # 原 JS: t.substr(3 & e[19] | 8, 1)
    # 3 & e[19] 取 e[19] 对应字符的索引值 & 3
    # 但由于 e[19] 是字符，需要先转为数值
    old_char_index = int(e[19], 16)  # 将十六进制字符转为数字 0-15
    new_index = (3 & old_char_index) | 8
    e[19] = t[new_index]

    # 5. 插入连字符
    e[8] = "-"
    e[13] = "-"
    e[18] = "-"
    e[23] = "-"

    # 6. 拼接并返回
    return "".join(e)


def generate_random_string() -> str:
    """
    生成单个随机字符串，符合特定格式：4位字母数字混合，第3位有50%概率替换为连字符'-'

    生成逻辑：
        1. 从 [a-zA-Z0-9] 中随机选取4个字符
        2. 以50%的概率将第3位（索引2）替换为 '-'

    Returns:
        str: 生成的随机字符串，长度为4（含'-'时也是4位，'-'占一位）
             例如: "z8VD", "o6-2", "G6Va", "rf-2"
    """
    # 定义字符集：大小写字母 + 数字
    charset = string.ascii_letters + string.digits

    # 随机选取4个字符
    chars = random.choices(charset, k=4)

    # 50%概率将第3位（索引2）替换为 '-'
    if random.random() < 0.5:
        chars[2] = '-'

    # 拼接成字符串返回
    return ''.join(chars)


def retry_on_failure(max_retries: int = 3, delay: int = 5, retry_delay: int = 320):
    """
    重试装饰器

    Args:
        max_retries: 最大重试次数
        delay: 普通重试延迟（秒）
        retry_delay: 风控重试延迟（秒）
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            last_result = None
            for attempt in range(max_retries + 1):
                try:
                    result = func(*args, **kwargs)
                    last_result = result

                    # 检查是否被风控
                    if isinstance(result, dict) and result.get("code") == 2:
                        error_msg = result.get("message", "")
                        if "异常操作行为" in error_msg:
                            print(f"   ⚠️ 检测到风控限制: {error_msg}")
                            if attempt < max_retries:
                                print(
                                    f"   🔄 等待 {retry_delay} 秒后重试 (第 {attempt + 1}/{max_retries} 次重试)...")
                                time.sleep(retry_delay)
                                continue
                            else:
                                print(f"   ❌ 风控重试次数已达上限")
                                return result

                    # 检查是否请求失败（success=False）
                    if isinstance(result, dict) and result.get("success") is False:
                        error_msg = result.get("message", "未知错误")
                        if attempt < max_retries:
                            print(f"   ⚠️ 请求失败: {error_msg}")
                            print(
                                f"   🔄 等待 {delay} 秒后重试 (第 {attempt + 1}/{max_retries} 次重试)...")
                            time.sleep(delay)
                            continue
                        else:
                            print(f"   ❌ 重试次数已达上限")
                            return result

                    return result

                except Exception as e:
                    if attempt < max_retries:
                        print(f"   ⚠️ 请求异常: {str(e)}")
                        print(
                            f"   🔄 等待 {delay} 秒后重试 (第 {attempt + 1}/{max_retries} 次重试)...")
                        time.sleep(delay)
                    else:
                        print(f"   ❌ 重试次数已达上限")
                        raise
            return last_result  # 所有重试都失败时返回最后的失败结果
        return wrapper
    return decorator


@retry_on_failure(max_retries=3, delay=5, retry_delay=320)
def get_risk_token_with_retry() -> Dict[str, Any]:
    """带重试的获取riskToken"""
    return get_risk_token()


def get_risk_token() -> Dict[str, Any]:
    """
    获取 riskToken（风险令牌）

    该函数会生成一个随机字符串，左右拼接固定的 A 和 B 字符串后，
    作为 Param 参数发送请求到风险识别接口，从返回的 data 字段中提取 token。

    Args:
        无参数，所有配置均为内部固定值

    Returns:
        Dict[str, Any]: 
            成功时返回 {"success": True, "data": "riskToken字符串", "message": "操作成功"}
            失败时返回 {"success": False, "message": "错误信息", "data": None}
    """

    # 固定的 A 和 B 字符串
    A = "j6JTUvz2q2J5l5l5l3Zf-OZ4GpNk-fYCl9GH-vN5-pGfl5NElOBpVOY2-37wGfRElOmklOBfG3Sf-9ZfVCBHq3Gg-9-mVfz8-prsVOr8-3G2PDJTUvRojh0EBCFePDJ8GaBABCk4VC7Hl9zeGp7gVCd5-fNCqvJCq9GglOSwVO-5V5owB2w2M_S2q2JhUv4pV2BTB5RQBCF4PDJCG6BAB_YXUfHndf42PDJFG6BA-Dw2MbY_BCF2j57Qzg42PDJTdvdpBCF2j57Qzg4tlv4tlv4QRgBtlv4QYYV2PDJkM_z2q2J8M5QXMsdXB2w2Gfo2qCZTB_JwBCF2Vp7fVCSs-po6GfBwlCJml5zwVpm2-3RCq9G6GCN2VCk2PDJQdbV2q2J2V5GwlC0mV3kp-9Y2Vv-kq9oe-5zwV3mmV5V4V3S8VaBTB5-kBCF6-Dw2r5YpBCF2V3k6VOTeVO7wB2w2GhB2q2Beq3BwqpZwqOS2PDJgM6BAP3z4VDw2rbB2qCSXqOkHq3kHq3rfV3o4V3z6Vaw2MbV2qCZTB_-pBCFePDJuM5z2qCZTB5N2BCFwPDJnlDBAVDw2GvR2BCu5Gveplaw2dbV2q2BwqflmMb-EqflmMb-EB2w2dfY2BCF2VpNE-OGgVCY5V5zsqOB4l3RmlCZfGCNEGvBgGpJk-Oo2PDJ_UaBABkdnMfdTla0JM5VXBDm-Uv-6Ms-nl_zuqgNqRgeNBDm-Uv-6Ms-nl_zTBZ8uGsJnrfL5dD0DGh-uG60alvHklhB7RbJud5Y6BD7wjOSwVOSwVOmOya0ZUhJEGszpROZeBblphpYWVD0wr8I8hpSTBZzpROZeyaBTB5-wdDBAB5-EVp0EGfzHq9-kG3JmlOSg-vGfVpR2VvN2-ClC-9YkB2w2U9e2BCu5Gveplaw2U9enBCu5Gveplaw2U9e6BCu5Gveplaw2U9eTBCu5Gveplaw2Gsz2qC"

    B = "w2dh-ErkEkBCF2JoopJ37wJ3kwJoo4JoJ9J3kHJooHJ37sJ3mOJoo8JoZeJoNDJoo8J37fJ3kHJ3Bwdh-ErkEZJoopJ37wJ3keB2w2Gh0wafYHBCF2VpV8GC7Hl9V8q9G6V9z8-CrHGvVeq3GglOr6VOmE-pV2Wz=="

    # 1. 生成随机字符串并拼接
    # random_str = generate_random_string()
    # param_value = A + random_str + B
    param_value = A + 'z8VD' + B

    # 2. 构造请求头
    headers = {
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6",
        "Cache-Control": "no-cache",
        "Connection": "keep-alive",
        "Origin": "https://elearningbluefe.e-chinalife.com",
        "Param": param_value,
        "Pragma": "no-cache",
        "Referer": "https://elearningbluefe.e-chinalife.com/",
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-site",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36 Edg/151.0.0.0",
        "dnt": "1",
        "sec-ch-ua": '"Not=A?Brand";v="99", "Microsoft Edge";v="151", "Chromium";v="151"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Windows"',
        "sec-gpc": "1"
    }

    # 3. 发送请求
    url = "https://newsris.e-chinalife.com/udid/c1?"

    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()  # 检查HTTP错误

        # 4. 解析返回的JSON
        result = response.json()

        # 5. 提取 data 字段作为 riskToken
        if result.get("status") == 2 and "data" in result:
            risk_token = result["data"]
            return {
                "success": True,
                "data": risk_token,
                "message": "获取riskToken成功"
            }
        else:
            error_msg = f"接口返回异常: status={result.get('status')}, 是否包含data={('data' in result)}"
            print(f"获取riskToken失败: {error_msg}")
            return {
                "success": False,
                "data": None,
                "message": error_msg
            }

    except requests.exceptions.RequestException as e:
        error_msg = f"网络请求失败: {str(e)}"
        print(error_msg)
        return {
            "success": False,
            "data": None,
            "message": error_msg
        }
    except json.JSONDecodeError as e:
        error_msg = f"JSON解析失败: {str(e)}"
        print(error_msg)
        return {
            "success": False,
            "data": None,
            "message": error_msg
        }
    except Exception as e:
        error_msg = f"未知错误: {str(e)}"
        print(error_msg)
        return {
            "success": False,
            "data": None,
            "message": error_msg
        }


@retry_on_failure(max_retries=3, delay=5, retry_delay=320)
def get_offering_list_with_retry(column_id: str, token: str, page_num: int = 1, page_size: int = 100) -> Dict[str, Any]:
    """带重试的获取课程列表（单页）"""
    return get_offering_list(column_id, token, page_num, page_size)


def get_offering_list(column_id: str, token: str, page_num: int = 1, page_size: int = 100) -> Dict[str, Any]:
    """
    获取课程列表（单页）

    Args:
        column_id: 课程栏目ID
        token: 用户登录token
        page_num: 页码，默认1
        page_size: 每页条数，默认100（上限100）

    Returns:
        dict: {
            "success": bool,
            "message": str,
            "data_list": list,  # 课程列表
            "total_count": int,  # 总记录数
            "current_page": int,
            "page_size": int
        }
    """
    url = f"https://elearningbluese.e-chinalife.com/els/learner-study/api/column/{column_id}/offeringList"

    params = {
        "__token": token,
        "pageNum": page_num,
        "pageSize": min(page_size, 100),  # 限制最大100
        "searchName": "",
        "status": ""
    }

    headers = {
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6",
        "Cache-Control": "no-cache",
        "Connection": "keep-alive",
        "Origin": "https://elearningbluefe.e-chinalife.com",
        "Pragma": "no-cache",
        "Referer": "https://elearningbluefe.e-chinalife.com/",
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-site",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36 Edg/151.0.0.0",
        "eplatform": "elsWeb",
        "sec-ch-ua": '"Not=A?Brand";v="99", "Microsoft Edge";v="151", "Chromium";v="151"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Windows"',
        "system": "els",
        "system-active": "els/blue eop/green"
    }

    try:
        response = requests.get(url, headers=headers,
                                params=params, timeout=10)
        response.raise_for_status()

        result = response.json()

        if result.get("code") != 0:
            return {
                "success": False,
                "message": result.get("msg", "请求失败"),
                "data_list": [],
                "total_count": 0,
                "current_page": page_num,
                "page_size": page_size
            }

        data = result.get("data", {})
        data_list = data.get("dataList", [])
        total_count = data.get("totalCount", 0)

        # 提取需要的字段
        formatted_list = []
        for item in data_list:
            offering = item.get("offering", {})
            formatted_list.append({
                "id": offering.get("id"),
                "name": offering.get("name"),
                "offeringCourseId": offering.get("offeringCourseId"),
                # "N": 未开始, "I": 已开始未完成, "C": 已完成
                "status": offering.get("status")
            })

        return {
            "success": True,
            "message": result.get("msg", "操作成功"),
            "data_list": formatted_list,
            "total_count": total_count,
            "current_page": page_num,
            "page_size": page_size
        }

    except Exception as e:
        return {
            "success": False,
            "message": f"请求失败: {str(e)}",
            "data_list": [],
            "total_count": 0,
            "current_page": page_num,
            "page_size": page_size
        }


def get_all_offering_list(column_id: str, token: str, page_size: int = 100) -> Dict[str, Any]:
    """
    获取完整的课程列表（自动处理分页）

    Args:
        column_id: 课程栏目ID
        token: 用户登录token
        page_size: 每页条数，默认100

    Returns:
        dict: {
            "success": bool,
            "message": str,
            "data_list": list,  # 所有课程列表
            "total_count": int   # 总记录数
        }
    """
    all_data = []
    page_num = 1
    total_count = 0

    print(f"🔄 正在获取课程列表...")

    while True:
        result = get_offering_list_with_retry(
            column_id, token, page_num, page_size)

        if not result["success"]:
            return {
                "success": False,
                "message": result["message"],
                "data_list": all_data,
                "total_count": total_count
            }

        data_list = result["data_list"]
        total_count = result["total_count"]

        all_data.extend(data_list)

        print(f"📄 已获取第 {page_num} 页，共 {len(data_list)} 条，累计 {len(all_data)} 条")

        # 判断是否还有下一页
        if len(data_list) < page_size or len(all_data) >= total_count:
            break

        page_num += 1

    print(f"✅ 获取完成，共 {len(all_data)} 条课程")

    return {
        "success": True,
        "message": "获取成功",
        "data_list": all_data,
        "total_count": total_count
    }


@retry_on_failure(max_retries=3, delay=5, retry_delay=320)
def refresh_course_progress_with_retry(offering_course_id: int, token: str) -> Dict[str, Any]:
    """带重试的刷新课程学习进度"""
    return refresh_course_progress(offering_course_id, token)


def refresh_course_progress(offering_course_id: int, token: str) -> Dict[str, Any]:
    """
    刷新课程学习进度

    Args:
        offering_course_id: 课程ID
        token: 用户登录token

    Returns:
        dict: {
            "success": bool,
            "message": str,
            "data": {
                "examScores": list,
                "remianStudyTime": int,  # 剩余学习时间（分钟）
                "shouldStudyTime": int,  # 应学习时间（分钟）
                "status": str            # 课程状态: N/I/C
            } or None
        }
    """
    url = f"https://elearningbluese.e-chinalife.com/els/learner-study/api/course/play/{offering_course_id}/refresh"

    params = {
        "__token": token
    }

    headers = {
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6",
        "Cache-Control": "no-cache",
        "Connection": "keep-alive",
        "Content-Type": "application/json",
        "Origin": "https://elearningbluefe.e-chinalife.com",
        "Pragma": "no-cache",
        "Referer": "https://elearningbluefe.e-chinalife.com/",
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-site",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36 Edg/151.0.0.0",
        "dnt": "1",
        "eplatform": "elsWeb",
        "sec-ch-ua": '"Not=A?Brand";v="99", "Microsoft Edge";v="151", "Chromium";v="151"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Windows"',
        "sec-gpc": "1",
        "system": "els",
        "system-active": "els/blue eop/green"
    }

    try:
        response = requests.post(url, headers=headers,
                                 params=params, json={}, timeout=10)
        response.raise_for_status()

        result = response.json()

        if result.get("code") != 0:
            return {
                "success": False,
                "message": result.get("msg", "请求失败"),
                "data": None
            }

        data = result.get("data", {})

        return {
            "success": True,
            "message": result.get("msg", "操作成功"),
            "data": {
                "examScores": data.get("examScores", []),
                "remianStudyTime": data.get("remianStudyTime"),
                "shouldStudyTime": data.get("shouldStudyTime"),
                "status": data.get("status")
            }
        }

    except Exception as e:
        return {
            "success": False,
            "message": f"刷新进度失败: {str(e)}",
            "data": None
        }


@retry_on_failure(max_retries=3, delay=5, retry_delay=320)
def get_course_info_with_retry(offering_course_id: int, token: str) -> Dict[str, Any]:
    """带重试的获取课程信息"""
    return get_course_info(offering_course_id, token)


def get_course_info(offering_course_id: int, token: str) -> Dict[str, Any]:
    """
    获取单节课程信息

    Args:
        offering_course_id: 课程ID（从offeringList接口获取的offeringCourseId）
        token: 用户登录token

    Returns:
        dict: {
            "success": bool,
            "message": str,
            "data": {
                "offerId": int,         # 课程包ID
                "courseId": int,        # 课程ID
                "name": str,            # 课程名称
                "duration": int,        # 时长（分钟）
                "finished": bool        # 是否已完成
            } or None
        }
    """
    url = f"https://elearningbluese.e-chinalife.com/els/learner-study/api/course/{offering_course_id}/info"

    params = {
        "__token": token
    }

    headers = {
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6",
        "Cache-Control": "no-cache",
        "Connection": "keep-alive",
        "Origin": "https://elearningbluefe.e-chinalife.com",
        "Pragma": "no-cache",
        "Referer": "https://elearningbluefe.e-chinalife.com/",
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-site",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36 Edg/151.0.0.0",
        "dnt": "1",
        "eplatform": "elsWeb",
        "sec-ch-ua": '"Not=A?Brand";v="99", "Microsoft Edge";v="151", "Chromium";v="151"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Windows"',
        "sec-gpc": "1",
        "system": "els",
        "system-active": "els/blue eop/green"
    }

    try:
        response = requests.get(url, headers=headers,
                                params=params, timeout=10)
        response.raise_for_status()

        result = response.json()

        if result.get("code") != 0:
            return {
                "success": False,
                "message": result.get("msg", "请求失败"),
                "data": None
            }

        data = result.get("data", {})

        # 提取需要的字段
        course_data = {
            "offerId": data.get("offerId"),
            "courseId": data.get("courseId"),
            "name": data.get("name"),
            "duration": data.get("duration"),  # 单位：分钟
            "finished": data.get("finished", False)
        }

        return {
            "success": True,
            "message": result.get("msg", "操作成功"),
            "data": course_data
        }

    except Exception as e:
        return {
            "success": False,
            "message": f"请求失败: {str(e)}",
            "data": None
        }


@retry_on_failure(max_retries=3, delay=5, retry_delay=320)
def get_course_menu_list_with_retry(offering_course_id: int, token: str) -> Dict[str, Any]:
    """带重试的获取课程菜单列表"""
    return get_course_menu_list(offering_course_id, token)


def get_course_menu_list(offering_course_id: int, token: str) -> Dict[str, Any]:
    """
    获取课程学习内容详情页数据

    Args:
        offering_course_id: 课程ID（从offeringList接口获取的offeringCourseId）
        token: 用户登录token

    Returns:
        dict: {
            "success": bool,
            "message": str,
            "data": {
                "remainStudyTime": str,         # 剩余学习时间
                "status": str,                  # 课程状态: N/I/C
                "courseMenuItemDtos": [         # 课程章节列表
                    {
                        "id": int,
                        "name": str,
                        "type": str,
                        "finished": bool,
                        "studiedTime": str,
                        "shouldStudyTime": str,
                        "remainStudyTime": str
                    }
                ]
            } or None
        }
    """
    url = f"https://elearningbluese.e-chinalife.com/els/learner-study/api/course/{offering_course_id}/menuListNew"

    params = {
        "__token": token
    }

    headers = {
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6",
        "Cache-Control": "no-cache",
        "Connection": "keep-alive",
        "Origin": "https://elearningbluefe.e-chinalife.com",
        "Pragma": "no-cache",
        "Referer": "https://elearningbluefe.e-chinalife.com/",
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-site",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36 Edg/151.0.0.0",
        "dnt": "1",
        "eplatform": "elsWeb",
        "sec-ch-ua": '"Not=A?Brand";v="99", "Microsoft Edge";v="151", "Chromium";v="151"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Windows"',
        "sec-gpc": "1",
        "system": "els",
        "system-active": "els/blue eop/green"
    }

    try:
        response = requests.get(url, headers=headers,
                                params=params, timeout=10)
        response.raise_for_status()

        result = response.json()

        if result.get("code") != 0:
            return {
                "success": False,
                "message": result.get("msg", "请求失败"),
                "data": None
            }

        data = result.get("data", {})

        # 提取需要的字段
        menu_list = []
        for item in data.get("courseMenuItemDtos", []):
            menu_list.append({
                "id": item.get("id"),
                "name": item.get("name"),
                "type": item.get("type"),
                "finished": item.get("finished", False),
                "studiedTime": item.get("studiedTime"),
                "shouldStudyTime": item.get("shouldStudyTime"),
                "remainStudyTime": item.get("remainStudyTime")
            })

        course_data = {
            "remainStudyTime": data.get("remainStudyTime"),
            "status": data.get("status"),
            "courseMenuItemDtos": menu_list
        }

        return {
            "success": True,
            "message": result.get("msg", "操作成功"),
            "data": course_data
        }

    except Exception as e:
        return {
            "success": False,
            "message": f"请求失败: {str(e)}",
            "data": None
        }


@retry_on_failure(max_retries=3, delay=5, retry_delay=320)
def save_course_progress_with_retry(
    token: str,
    risk_token: str,
    rco_id: int,
    course_id: int,
    classroom_id: int,
    learner_attempt_id: str,
    attempt_token: str,
    time: int = 0,
    location: int = 0,
    raw_status: str = "I",
    is_finished: bool = False
) -> Dict[str, Any]:
    """带重试的上报课程学习进度"""
    return save_course_progress(
        token, risk_token, rco_id, course_id, classroom_id,
        learner_attempt_id, attempt_token, time, location, raw_status, is_finished
    )


def save_course_progress(
    token: str,
    risk_token: str,
    rco_id: int,
    course_id: int,
    classroom_id: int,
    learner_attempt_id: str,
    attempt_token: str,
    time: int = 0,
    location: int = 0,
    raw_status: str = "I",
    is_finished: bool = False
) -> Dict[str, Any]:
    """
    上报课程学习进度

    Args:
        token: 用户登录token
        risk_token: 风险令牌（从get_risk_token获取）
        rco_id: 课程章节ID（从menuListNew接口的courseMenuItemDtos中获取的id）
        course_id: 课程ID（从course/info接口获取的courseId）
        classroom_id: 课程包ID（从course/info接口获取的offerId）
        learner_attempt_id: 学习尝试ID（首次上报时的毫秒级时间戳）
        attempt_token: 尝试令牌（uuid生成的随机字符串）
        time: 本次已观看视频时长（秒），默认0
        location: 当前进度条位置（秒），默认0
        raw_status: 学习状态，'I'为进行中，'C'为已完成，默认'I'
        is_finished: 是否已完成课程，True时会自动将raw_status设为'C'

    Returns:
        dict: {
            "success": bool,
            "message": str,
            "code": int  # 接口返回的code
        }
    """
    url = f"https://elearningbluese.e-chinalife.com/els/learner-study/api/course/play/save?__token={token}"

    # 如果课程已完成，将状态设为'C'
    if is_finished:
        raw_status = "C"

    # 构建请求体
    payload = {
        "riskToken": risk_token,
        "rcoId": rco_id,
        "courseId": course_id,
        "clientType": "PC",
        "classroomId": str(classroom_id),  # 转为字符串
        "rawStatus": raw_status,
        "time": time,
        "location": location,
        "learnerAttemptId": learner_attempt_id,
        "attemptToken": attempt_token
    }

    # 如果课程已完成，将time和location除外的参数全部变成字符串形式
    if is_finished:
        payload["riskToken"] = str(payload["riskToken"])
        payload["rcoId"] = str(payload["rcoId"])
        payload["courseId"] = str(payload["courseId"])
        payload["clientType"] = str(payload["clientType"])
        payload["classroomId"] = str(payload["classroomId"])
        payload["rawStatus"] = str(payload["rawStatus"])
        payload["learnerAttemptId"] = str(payload["learnerAttemptId"])
        payload["attemptToken"] = str(payload["attemptToken"])

    headers = {
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6",
        "Cache-Control": "no-cache",
        "Connection": "keep-alive",
        "Content-Type": "application/json",
        "Origin": "https://elearningbluefe.e-chinalife.com",
        "Pragma": "no-cache",
        "Referer": "https://elearningbluefe.e-chinalife.com/",
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-site",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36 Edg/151.0.0.0",
        "eplatform": "elsWeb",
        "sec-ch-ua": '"Not=A?Brand";v="99", "Microsoft Edge";v="151", "Chromium";v="151"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Windows"',
        "system": "els",
        "system-active": "els/blue eop/green"
    }

    try:
        response = requests.post(url, headers=headers,
                                 json=payload, timeout=10)
        response.raise_for_status()

        result = response.json()
        code = result.get("code", -1)
        msg = result.get("msg", "")

        return {
            "success": code == 0,
            "message": msg,
            "code": code
        }

    except Exception as e:
        return {
            "success": False,
            "message": f"上报失败: {str(e)}",
            "code": -1
        }


def auto_study_course(offering_course_id: int, token: str) -> Dict[str, Any]:
    """
    自动完成单个课程的学习

    流程：
    1. 获取课程信息和章节列表
    2. 获取riskToken和生成attemptToken、learnerAttemptId
    3. 每隔一段时间上报一次进度，每次time和location分别递增
    4. 每次上报后刷新学习进度、检查课程状态
    5. 课程完成后进行最终上报

    Args:
        offering_course_id: 课程ID
        token: 用户登录token

    Returns:
        dict: {
            "success": bool,
            "message": str,
            "course_name": str,
            "total_reports": int,  # 总上报次数
            "total_time": int      # 总学习时长（秒）
        }
    """
    # 获取课程基本信息
    course_name = f"课程_{offering_course_id}"
    print(f"\n📚 开始学习课程: {offering_course_id}")

    course_info_result = get_course_info_with_retry(offering_course_id, token)
    if not course_info_result["success"] or not course_info_result["data"]:
        return {
            "success": False,
            "message": f"获取课程信息失败: {course_info_result.get('message', '')}",
            "course_name": course_name,
            "total_reports": 0,
            "total_time": 0
        }

    course_data = course_info_result["data"]
    course_name = course_data.get("name", "未知课程")
    classroom_id = course_data.get("offerId")
    course_id = course_data.get("courseId")

    print(f"   [{course_name}] classroomId: {classroom_id}")
    print(f"   [{course_name}] courseId: {course_id}")

    # 获取课程章节列表，获取rcoId
    menu_result = get_course_menu_list_with_retry(offering_course_id, token)
    if not menu_result["success"] or not menu_result["data"]:
        return {
            "success": False,
            "message": f"获取课程章节失败: {menu_result.get('message', '')}",
            "course_name": course_name,
            "total_reports": 0,
            "total_time": 0
        }

    menu_data = menu_result["data"]
    menu_items = menu_data.get("courseMenuItemDtos", [])

    if not menu_items:
        return {
            "success": False,
            "message": "课程没有可学习的章节",
            "course_name": course_name,
            "total_reports": 0,
            "total_time": 0
        }

    # 查找第一个未完成的章节
    rco_id = None
    for item in menu_items:
        # if not item.get("finished", False):
        rco_id = item.get("id")
        break

    # 如果没有未完成的章节，说明课程已完成
    if rco_id is None:
        print(f"   [{course_name}] 所有章节已完成，课程已完成")
        return {
            "success": True,
            "message": "课程已完成，无需学习",
            "course_name": course_name,
            "total_reports": 0,
            "total_time": 0
        }

    print(f"   [{course_name}] rcoId: {rco_id}")

    # 获取riskToken
    risk_token_result = get_risk_token_with_retry()
    if not risk_token_result["success"]:
        return {
            "success": False,
            "message": "获取riskToken失败",
            "course_name": course_name,
            "total_reports": 0,
            "total_time": 0
        }
    risk_token = risk_token_result["data"]
    print(f"   [{course_name}] riskToken: {risk_token}")

    # 生成固定的attemptToken和learnerAttemptId
    attempt_token = uuid()
    learner_attempt_id = str(int(time.time() * 1000))  # 毫秒级时间戳
    print(f"   [{course_name}] attemptToken: {attempt_token}")
    print(f"   [{course_name}] learnerAttemptId: {learner_attempt_id}")

    # 开始学习循环
    time_seconds = 0  # 初始值为0
    location_seconds = 0  # 初始值为0
    report_count = 0
    is_course_finished = False
    check_interval = 30  # 上报间隔

    print(f"\n[{course_name}] ⏳ 开始学习，每{check_interval}秒上报一次进度...")
    print("-" * 60)

    while not is_course_finished:
        # 上报进度 - 先上报当前值，再增加
        result = save_course_progress_with_retry(
            token=token,
            risk_token=risk_token,
            rco_id=rco_id,
            course_id=course_id,
            classroom_id=classroom_id,
            learner_attempt_id=learner_attempt_id,
            attempt_token=attempt_token,
            time=time_seconds,  # 当前值
            location=location_seconds,  # 当前值
            raw_status="I",
            is_finished=False
        )
        # result = None
        # retry_count = 0
        # max_report_retries = 3
        # while retry_count < max_report_retries:
        #     result = save_course_progress_with_retry(
        #         token=token,
        #         risk_token=risk_token,
        #         rco_id=rco_id,
        #         course_id=course_id,
        #         classroom_id=classroom_id,
        #         learner_attempt_id=learner_attempt_id,
        #         attempt_token=attempt_token,
        #         time=time_seconds,  # 当前值
        #         location=location_seconds,  # 当前值
        #         raw_status="I",
        #         is_finished=False
        #     )
        #     if result["success"]:
        #         break
        #     retry_count += 1
        #     print(f"   [{course_name}] ⚠️ 第{retry_count}次重试上报...")
        #     time.sleep(10)

        # 重试后依然上报失败
        if result and not result["success"]:
            print(
                f"   [{course_name}] ❌ 第{report_count+1}次上报失败: {result['message']}")
            return {
                "success": False,
                "message": f"上报进度失败: {result['message']}",
                "course_name": course_name,
                "total_reports": report_count+1,
                "total_time": time_seconds
            }

        report_count += 1
        print(
            f"   [{course_name}] ✅ 第{report_count}次上报成功 (time={time_seconds}s, location={location_seconds}s)")

        # 上报完成后递增
        time_seconds += 60
        location_seconds += 60

        # 等待一段时间再继续（模拟真实学习间隔）
        time.sleep(check_interval)

        # 刷新学习进度
        print(f"   [{course_name}] 刷新学习进度...")
        refresh_result = refresh_course_progress_with_retry(
            offering_course_id, token)
        if refresh_result["success"] and refresh_result["data"]:
            data = refresh_result["data"]
            print(
                f"   [{course_name}] 刷新成功 - 状态: {data['status']}, 剩余时间: {data['remianStudyTime']}分钟, 应学时间: {data['shouldStudyTime']}分钟")
        else:
            print(
                f"   [{course_name}] ⚠️ 刷新进度失败: {refresh_result.get('message', '')}，继续学习...")

        # 检查课程状态
        check_result = get_course_menu_list_with_retry(
            offering_course_id, token)
        if not check_result["success"] or not check_result["data"]:
            print(f"   [{course_name}] ⚠️ 检查课程状态失败，继续学习...")
            continue

        check_data = check_result["data"]
        current_status = check_data.get("status")
        remain_time = check_data.get("remainStudyTime")

        # 显示当前进度
        print(f"   [{course_name}] 📊 状态: {current_status}, 剩余时间: {remain_time}")

        # 如果课程已完成
        if current_status == "C":
            print(f"\n[{course_name}] 🎉 课程已完成!")
            is_course_finished = True

            # 课程完成后的最终上报
            print(f"\n[{course_name}] 📤 执行最终上报 (is_finished=True)...")

            # 生成新的attemptToken和learnerAttemptId
            new_attempt_token = uuid()
            new_learner_attempt_id = str(int(time.time() * 1000))

            final_result = save_course_progress_with_retry(
                token=token,
                risk_token=risk_token,
                rco_id=rco_id,
                course_id=course_id,
                classroom_id=classroom_id,
                learner_attempt_id=new_learner_attempt_id,
                attempt_token=new_attempt_token,
                time=0,  # time重置为0
                location=location_seconds,  # location继续递增
                raw_status="C",
                is_finished=True
            )

            if final_result["success"]:
                print(f"   [{course_name}] ✅ 最终上报成功")
                return {
                    "success": True,
                    "message": "课程学习完成",
                    "course_name": course_name,
                    "total_reports": report_count,
                    "total_time": time_seconds
                }
            else:
                print(f"   [{course_name}] ❌ 最终上报失败: {final_result['message']}")
                return {
                    "success": False,
                    "message": f"最终上报失败: {final_result['message']}",
                    "course_name": course_name,
                    "total_reports": report_count,
                    "total_time": time_seconds
                }

    return {
        "success": False,
        "message": "未知错误",
        "course_name": course_name,
        "total_reports": report_count,
        "total_time": time_seconds
    }


def study_course_task(offering_course_id: int, token: str, course_name: str = "") -> Dict[str, Any]:
    """
    单个课程学习任务（用于多线程）

    Args:
        offering_course_id: 课程ID
        token: 用户登录token
        course_name: 课程名称（可选）

    Returns:
        dict: 学习结果
    """
    # # 在开始学习前添加随机延迟
    # initial_delay = random.uniform(0, 10)
    # print(f"   [{course_name}] 随机延迟 {initial_delay:.1f} 秒后开始...")
    # time.sleep(initial_delay)

    print(f"\n🔄 线程启动: 课程ID={offering_course_id}, 名称={course_name or '未知'}")
    result = auto_study_course(offering_course_id, token)

    status = "✅ 完成" if result["success"] else "❌ 失败"
    print(
        f"{status} 课程: {result['course_name']}, 上报次数: {result['total_reports']}, 学习时长: {result['total_time']}秒")

    return result


def batch_study_courses(column_id: str, max_workers: int = 15, token: Optional[str] = None) -> Dict[str, Any]:
    """
    批量学习课程（多线程）

    Args:
        column_id: 课程栏目ID
        max_workers: 最大并发线程数，默认15
        token: 可选的登录token，如果提供则直接使用，否则扫码登录

    Returns:
        dict: {
            "success": bool,
            "message": str,
            "total_courses": int,
            "completed_courses": int,
            "failed_courses": int,
            "results": list
        }
    """
    print("=" * 80)
    print("📱 批量刷课程序启动")
    print("=" * 80)

    # 1. 登录
    if token:
        # 使用提供的token直接登录
        print(f"\n🔑 使用提供的Token登录...")
        login_result = login_with_token(token)
    else:
        # 扫码登录
        login_result = login_with_qrcode()

    if not login_result["success"]:
        print(f"❌ 登录失败: {login_result['message']}")
        return {
            "success": False,
            "message": f"登录失败: {login_result['message']}",
            "total_courses": 0,
            "completed_courses": 0,
            "failed_courses": 0,
            "results": []
        }

    token = str(login_result["login_token"])
    print(f"\n✅ 登录成功!")
    print(f"🔑 登录Token: {token}")

    # 2. 获取课程列表
    print(f"\n🔄 获取课程列表 (columnId={column_id})")
    list_result = get_all_offering_list(column_id, token)

    if not list_result["success"] or not list_result["data_list"]:
        print(f"❌ 获取课程列表失败: {list_result.get('message', '未获取到课程数据')}")
        return {
            "success": False,
            "message": f"获取课程列表失败: {list_result.get('message', '未获取到课程数据')}",
            "total_courses": 0,
            "completed_courses": 0,
            "failed_courses": 0,
            "results": []
        }

    courses = list_result["data_list"]
    print(f"✅ 获取成功，共 {len(courses)} 条课程")

    # 显示课程列表
    for i, course in enumerate(courses, 1):
        status_map = {"N": "未开始", "I": "进行中", "C": "已完成"}
        status_text = status_map.get(course["status"], course["status"])
        print(f"   {i}. {course['name']} (状态: {status_text})")

    # 3. 多线程学习
    print(f"\n🔄 开始多线程学习 (并发数: {max_workers})")
    print("-" * 80)

    results = []
    completed_count = 0
    failed_count = 0
    skipped_count = 0

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_course = {}
        for idx, course in enumerate(courses):
            if course["status"] == "C":
                print(f"⏭️ 跳过已完成课程: {course['name']}")
                skipped_count += 1
                continue

            # 每提交一个任务后等待，防止服务器风控或限流
            if idx > 0:  # 第一个任务不等待
                time.sleep(15)

            future = executor.submit(
                study_course_task,
                course["offeringCourseId"],
                token,
                course["name"]
            )
            future_to_course[future] = course

        # 等待所有任务完成
        for future in as_completed(future_to_course):
            course = future_to_course[future]
            try:
                result = future.result()
                results.append(result)
                if result["success"]:
                    completed_count += 1
                else:
                    failed_count += 1
            except Exception as e:
                print(f"❌ 课程 {course['name']} 执行异常: {str(e)}")
                failed_count += 1
                results.append({
                    "success": False,
                    "message": f"执行异常: {str(e)}",
                    "course_name": course["name"],
                    "total_reports": 0,
                    "total_time": 0
                })

    # 4. 统计结果
    print("\n" + "=" * 80)
    print("📊 刷课完成统计:")
    print(f"   总课程数: {len(courses)}")
    print(f"   已完成课程: {completed_count}")
    print(f"   失败课程: {failed_count}")
    print(f"   跳过课程(已完成的): {skipped_count}")
    print("=" * 80)

    # 显示失败课程详情
    if failed_count > 0:
        print("\n❌ 失败课程列表:")
        for result in results:
            if not result["success"]:
                print(
                    f"   - {result.get('course_name', '未知')}: {result.get('message', '未知错误')}")

    return {
        "success": True,
        "message": "批量刷课完成",
        "total_courses": len(courses),
        "completed_courses": completed_count,
        "failed_courses": failed_count,
        "skipped_courses": skipped_count,
        "results": results
    }


if __name__ == "__main__":
    import sys

    # 检查是否通过命令行参数传入token
    # 用法: python main.py [token]
    if len(sys.argv) > 1:
        token = sys.argv[1]
        print(f"📌 使用命令行参数提供的Token")
        result = batch_study_courses(
            column_id="28642091287",
            token=token
        )
    else:
        # 询问用户是否使用已有token
        print("=" * 80)
        print("🔑 请选择登录方式:")
        print("   1. 扫码登录 (推荐)")
        print("   2. 输入已有Token登录")
        print("=" * 80)

        choice = input("请选择 (1/2): ").strip()

        if choice == "2":
            token = input("请输入您的登录Token: ").strip()
            if not token:
                print("❌ Token不能为空，使用扫码登录")
                result = batch_study_courses(
                    column_id="28642091287"
                )
            else:
                result = batch_study_courses(
                    column_id="28642091287",
                    token=token
                )
        else:
            result = batch_study_courses(
                column_id="28642091287"
            )

    if result["success"]:
        print(f"\n🎉 所有课程学习完成!")
    else:
        print(f"\n❌ 刷课失败: {result['message']}")
