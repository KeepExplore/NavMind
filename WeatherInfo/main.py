import urllib.parse
import urllib.request
import json
import base64
import time


# 全局变量
g_token = ""
g_mmsi = "413876425"  # 长航货运003


def main():
    global g_token
    print("---获取岸基中心系统的Token---\n")
    g_token = getToken()

    if g_token:
        print("---开始获取气象信息---\n")
        getWeatherInfo()


def getToken():  # 获取Token
    # 1. 配置参数
    base_url = "http://118.31.67.200:8689"
    token_path = "/api/uaa/oauth/token"
    timeout = 10

    # 2. POST表单参数
    params = {
        "username": "hlxsso",
        "password": "ClmZA6GWQ7]NwqJBiB_Nw3",
        "scope": "all",
        "grant_type": "password",
        "tenantCode": "90001"
    }

    # 3. 请求头：Basic认证
    headers = {
        "Authorization": "Basic Y2xpZW50OnNlY3JldA=="
    }

    # 4. 编码表单数据
    data = urllib.parse.urlencode(params).encode('utf-8')

    # 5. 构建完整请求URL
    full_url = urllib.parse.urljoin(base_url, token_path)

    try:
        # 6. 创建请求对象
        req = urllib.request.Request(
            full_url, data=data, headers=headers, method='POST')

        # 在发送请求前记录开始时间
        start_time = time.time()

        # 7. 发送请求（设置超时）
        with urllib.request.urlopen(req, timeout=timeout) as response:
            # 判断响应状态码
            if response.getcode() == 200:
                print("HTTP Token request successful")
                # 读取并解析JSON
                response_body = response.read().decode('utf-8')
                json_data = json.loads(response_body)

                # 获取access_token
                access_token = json_data.get("access_token", "")
                if access_token:
                    # 计算总耗时（包含响应读取和解析时间）
                    total_time = round((time.time() - start_time) * 1000, 2)
                    print(f"获取Token总耗时: {total_time} ms")

                    print(f"HTTP Token: {access_token}")
                    return access_token
                else:
                    print("ERROR: access_token is empty")
                    return access_token
            else:
                # 计算总耗时
                total_time = round((time.time() - start_time) * 1000, 2)
                print(f"ERROR: access_token is empty, 总耗时: {total_time} ms")

                print(
                    f"ERROR: Token Request failed, status code: {response.getcode()}")
                return None

    except urllib.error.URLError as e:
        print(f"ERROR: HTTP request failed: {str(e)}")
        return None
    except json.JSONDecodeError as e:
        print(f"ERROR: JSON parsing error: {str(e)}")
        return None


def getWeatherInfo():  # 获取气象信息
    global g_token, g_mmsi
    # 接口配置
    base_url = "http://118.31.67.200:8689"
    weather_path = "/api/admin/geoInfo/getMeteorologyListV2"
    timeout = 10

    # 1. 请求头：使用全局Token
    headers = {
        "Authorization": g_token
    }

    # 2. 请求参数：mmsi + 当前时间
    params = {
        "mmsi": g_mmsi,
        "dateTime": getCurrentDate()
    }

    # 3. 拼接GET请求参数
    query_string = urllib.parse.urlencode(params)
    full_url = f"{urllib.parse.urljoin(base_url, weather_path)}?{query_string}"

    try:
        # 4. 创建GET请求
        req = urllib.request.Request(full_url, headers=headers, method='GET')
        start_time = time.time()

        # 5. 发送请求
        with urllib.request.urlopen(req, timeout=timeout) as response:
            if response.getcode() == 200:
                print("Weather request successful")
                response_body = response.read().decode('utf-8')

                # 解析JSON
                try:
                    json_data = json.loads(response_body)

                    # 【与C++完全一致】添加 msgtype 字段
                    # 对应C++ INS_MESSAGE_TYPE::INS_Weather
                    json_data["msgtype"] = "INS_Weather"

                    # 输出最终JSON（日志用）
                    json_total = json.dumps(json_data, ensure_ascii=False)
                    print(f"[Weather] message size: {len(json_total)}")
                    print(f"气象信息完整数据:\n{json_total}")

                    return json_data

                except json.JSONDecodeError as e:
                    print(f"ERROR: JSON parsing error: {str(e)}")
                    return None
            else:
                print(
                    f"ERROR: Weather Request failed, status code: {response.getcode()}")
                return None

    except urllib.error.URLError as e:
        print(f"ERROR: Weather HTTP request failed: {str(e)}")
        return None


def getCurrentDate():
    """
    获取当前时间字符串
    """
    currentData = time.strftime("%Y-%m-%d", time.localtime())
    print(f"CurrentDate: {currentData}")
    return currentData
    # return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())


if __name__ == '__main__':
    main()
