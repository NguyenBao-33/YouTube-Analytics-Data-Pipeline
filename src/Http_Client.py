import requests 

from requests.adapters import HTTPAdapter 
from urllib3.util.retry import Retry 

class HttpClient:

    def __init__(self, timeout=30):
        self.timeout = timeout
        self.session = self._create_session()


    def _create_session(self): 

        session=requests.Session()

        #chính sách retry 
        retry_strategy=Retry(
            total=3,  # tổng số lần thử là 3
            backoff_factor=1 , # công thức chờ : factor * 2^(n-1)
            status_forcelist=[429,500,502,503,504], # chỉ retry khi gặp các mã này 
            allowed_methods=["GET"], # chỉ cho method là GET 
            respect_retry_after_header= True
        )

        # khởi tạo http Adapter 
        adapter = HTTPAdapter(
            pool_connections=5,  # số connection là 30
            pool_maxsize=10,        # max chưa 
            max_retries=retry_strategy,
            pool_block=True,   # nếu pool đã đầy thì đưa các requets đang chờ vào hàng đợi
        )

        session.mount("http://",adapter) # mount tới adapter đã được cấu hình
        session.mount("https://", adapter)

        return session 


    def get(self,url,params=None,headers=None,timeout=None):
        response=self.session.get(
            url,
            params=params,
            headers=headers,
            timeout=self.timeout if timeout is None else timeout,
        )
        return response

    def close(self):
        self.session.close()

    def __enter__(self):
        return self 
    def __exit__(self,exc_type,exc_value,traceback):
        self.close()
