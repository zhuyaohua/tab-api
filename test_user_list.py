import requests

# 测试用户列表接口
def test_user_list():
    # 先登录获取token
    login_url = "http://127.0.0.1:8000/api/v1/user/login"
    login_data = {
        "username": "shenfan",
        "password": "STEEL@2026"
    }
    
    login_response = requests.post(login_url, data=login_data)
    print(f"登录响应: {login_response.text}")
    
    if login_response.status_code != 200:
        print("登录失败，无法测试用户列表接口")
        return
    
    login_result = login_response.json()
    token = login_result.get("data", {}).get("token")
    
    if not token:
        print("获取token失败，无法测试用户列表接口")
        return
    
    # 设置请求头，包含token
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    # 测试1：基本分页查询
    print("\n=== 测试1：基本分页查询 ===")
    list_url = "http://127.0.0.1:8000/api/v1/user/list"
    list_params = {
        "page": 1,
        "size": 10
    }
    
    list_response = requests.get(list_url, params=list_params, headers=headers)
    print(f"状态码: {list_response.status_code}")
    print(f"响应内容: {list_response.text}")
    
    # 测试2：用户名模糊查询
    print("\n=== 测试2：用户名模糊查询 ===")
    list_params_with_filter = {
        "page": 1,
        "size": 10,
        "username__ilike": "shen"
    }
    
    list_response_with_filter = requests.get(list_url, params=list_params_with_filter, headers=headers)
    print(f"状态码: {list_response_with_filter.status_code}")
    print(f"响应内容: {list_response_with_filter.text}")
    
    # 测试3：调整分页大小
    print("\n=== 测试3：调整分页大小 ===")
    list_params_with_size = {
        "page": 1,
        "size": 5
    }
    
    list_response_with_size = requests.get(list_url, params=list_params_with_size, headers=headers)
    print(f"状态码: {list_response_with_size.status_code}")
    print(f"响应内容: {list_response_with_size.text}")

if __name__ == "__main__":
    test_user_list()