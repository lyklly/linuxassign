# Addition Code Library

这个代码库模拟了Linux内核风格的宏定义和函数指针挂接机制。

## 结构说明

### 头文件
- `types.h` - 定义了基础数据结构，包含函数指针字段
- `macros.h` - 定义了类似Linux内核的宏，展开后为 `do { ... } while(0)` 格式
- `handlers.h` - 工作队列和事件处理函数的声明
- `device.h` - 设备操作函数的声明
- `subsystem.h` - 子系统初始化函数的声明
- `module.h` - 模块函数的声明

### C文件
- `handlers.c` - 实现工作队列和事件处理函数
- `device.c` - 实现设备操作函数
- `subsystem.c` - 使用宏进行子系统初始化
- `module.c` - 使用宏进行模块初始化

## 宏说明

所有宏都按照Linux内核风格设计，展开后是 `do { ... } while(0)` 格式，并且包含函数指针赋值操作。

### INIT_DELAYED_WORK(dwork, func_ptr)
类似于Linux内核中的 `INIT_DELAYED_WORK`，展开后包含：
```c
((&(dwork)->work)->func) = (func_ptr);
```

### INIT_WORK(work, func_ptr)
初始化工作队列结构，展开后包含：
```c
((work)->func) = (func_ptr);
```

### INIT_EVENT_HANDLER(handler, cb_func, ctx)
初始化事件处理器，展开后包含：
```c
((handler)->handler) = (cb_func);
```

### SETUP_DEVICE_OPS(dev, init_fn, start_fn, stop_fn, release_fn)
设置设备操作函数指针，展开后包含多个函数指针赋值：
```c
((dev)->ops.init) = (init_fn);
((dev)->ops.start) = (start_fn);
...
```

### REGISTER_CALLBACK(entry, cb_func, user_data)
注册回调函数，展开后包含：
```c
((entry)->callback) = (cb_func);
```

## 特点

1. **函数指针和函数分离定义**：函数指针字段定义在 `types.h` 中的结构体里，而具体的函数实现分散在 `handlers.c` 和 `device.c` 中
2. **宏展开为do-while(0)格式**：所有宏都展开为 `do { ... } while(0)` 格式，这是Linux内核的标准做法
3. **包含函数指针赋值**：每个宏展开后都包含至少一条函数指针赋值语句
4. **无main函数**：这是一个库代码，不包含main函数，类似于Linux内核模块

