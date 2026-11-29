"""
“上下文管理器”是你可以在 with 语句中使用的任意 Python 对象。

例如，你可以用 with 来读取文件：
"""
with open("./somefile.txt") as f:
    contents = f.read()
    print(contents)

"""
在 Python 中，你可以通过创建一个带有 __enter__() 和 __exit__() 方法的类来创建上下文管理器。

你也可以在 FastAPI 的带有 yield 的依赖中通过在依赖函数内部使用 with 或 async with 语句来使用它们
"""

class MySuperContextManager:
    def __init__(self):
        self.db=DBSession()

    def __enter__(self):
        return self.db

    def __exit__(self, exc_type, exc, tb):
        self.db.close()


async def get_db():
    with MySuperContextManager() as db:
        yield db