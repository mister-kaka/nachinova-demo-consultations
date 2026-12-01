# Практическая работа

## Знакомство с API ОС Linux

Консультации по подготовке к демонстрационному экзамену

**Выполнила:** ст. гр. 3-ИСП9-54 Начинова М. Д.  
**Проверила:** преподаватель Кондыбаева А. Б.

*Москва, 2026*

---

**Цель.** Изучить программный интерфейс (API) ОС Linux на примерах из материалов преподавателя: процессы, файлы, память, каналы, сигналы, сокеты, каталоги, а также инструменты strace, ltrace и man.

## Ход выполнения

### Подготовка

*Установка gcc*

![API Linux 0 установка gcc](screens/API_Linux_0_установка_gcc.png)

*Проверка версий gcc, strace и ltrace*

![API Linux 0 подготовка](screens/API_Linux_0_подготовка.png)

> В ROSA я ставила пакеты через dnf, а не через apt. Поэтому gcc я поставила командой sudo dnf install gcc. Команды ltrace у меня нет, про это написано в разделе 10.

### 3.1. Управление процессами (fork_demo.c)

*Код*

![API Linux 3 1 fork код](screens/API_Linux_3_1_fork_код.png)

*Запуск*

![API Linux 3 1 fork запуск](screens/API_Linux_3_1_fork_запуск.png)

### 3.2. Файловый ввод-вывод (file_io.c)

*Код*

![API Linux 3 2 file io код](screens/API_Linux_3_2_file_io_код.png)

*Запуск*

![API Linux 3 2 file io запуск](screens/API_Linux_3_2_file_io_запуск.png)

### 3.3. Управление памятью (mmap_demo.c)

*Код*

![API Linux 3 3 mmap код](screens/API_Linux_3_3_mmap_код.png)

*Запуск*

![API Linux 3 3 mmap запуск](screens/API_Linux_3_3_mmap_запуск.png)

### 3.4. Каналы (pipe_demo.c)

*Код*

![API Linux 3 4 pipe код](screens/API_Linux_3_4_pipe_код.png)

*Запуск*

![API Linux 3 4 pipe запуск](screens/API_Linux_3_4_pipe_запуск.png)

### 3.5. Сигналы (signal_demo.c)

*Код*

![API Linux 3 5 signal код](screens/API_Linux_3_5_signal_код.png)

*Запуск, остановка по Ctrl+C*

![API Linux 3 5 signal запуск 1](screens/API_Linux_3_5_signal_запуск_1.png)

*Запуск, остановка командой kill: первый терминал (PID 17496)*

![API Linux 3 5 signal запуск 2a](screens/API_Linux_3_5_signal_запуск_2a.png)

*Команда kill -SIGTERM 17496 во втором терминале*

![API Linux 3 5 signal запуск 2b](screens/API_Linux_3_5_signal_запуск_2b.png)

*Результат в первом терминале*

![API Linux 3 5 signal запуск 2c](screens/API_Linux_3_5_signal_запуск_2c.png)

### 4. Сокеты: TCP-сервер (tcp_server.c)

*Код*

![API Linux 4 tcp код](screens/API_Linux_4_tcp_код.png)

*Запуск сервера (первый терминал)*

![API Linux 4 tcp запуск 1](screens/API_Linux_4_tcp_запуск_1.png)

*Подключение клиента: nc 127.0.0.1 8080 (второй терминал)*

![API Linux 4 tcp запуск 2](screens/API_Linux_4_tcp_запуск_2.png)

*Сервер после подключения клиента (первый терминал)*

![API Linux 4 tcp запуск 3](screens/API_Linux_4_tcp_запуск_3.png)

> В материалах нет клиента для сервера, поэтому я подключилась к нему программой nc.

### 5. Каталоги (list_dir.c)

*Код*

![API Linux 5 list dir код](screens/API_Linux_5_list_dir_код.png)

*Запуск без аргумента (текущая папка)*

![API Linux 5 list dir запуск 1](screens/API_Linux_5_list_dir_запуск_1.png)

*Запуск с аргументом /etc*

![API Linux 5 list dir запуск 2](screens/API_Linux_5_list_dir_запуск_2.png)

### 7.1. Отладка с помощью strace

*strace ./file_io*

![API Linux 7 1 strace 1](screens/API_Linux_7_1_strace_1.png)

*Запись трассировки в файл: strace -o trace.log ./file_io*

![API Linux 7 1 strace 2a](screens/API_Linux_7_1_strace_2a.png)

*Просмотр файла: head trace.log*

![API Linux 7 1 strace 2b](screens/API_Linux_7_1_strace_2b.png)

*Сводка по системным вызовам: strace -c ./file_io*

![API Linux 7 1 strace 3](screens/API_Linux_7_1_strace_3.png)

*Только open, read и write: strace -e open,read,write ./file_io*

![API Linux 7 1 strace 4](screens/API_Linux_7_1_strace_4.png)

> В этом запуске строк с open нет, видны только read и write. Я думаю, что программа вызывает openat, а не open.

*Только openat, read и write: strace -e openat,read,write ./file_io*

![API Linux 7 1 strace 5](screens/API_Linux_7_1_strace_5.png)

> С openat открытие файла example.txt в выводе появилось.

### 7.2. Анализ с помощью ltrace

*Попытка запуска и установки ltrace*

![API Linux 7 2 ltrace](screens/API_Linux_7_2_ltrace.png)

*Поиск пакета в репозиториях: dnf search ltrace*

![API Linux 7 2 ltrace поиск](screens/API_Linux_7_2_ltrace_поиск.png)

> В ROSA программы ltrace нет. Я попробовала её установить через dnf, но dnf написал, что такого пакета нет. В поиске нашёлся только babeltrace, но это другая программа, и ltrace она не заменяет. Поэтому вывод ltrace ./file_io я получить не смогла.

### 7.3. Справка man

*man 2 fork*

![API Linux 7 3 man 1](screens/API_Linux_7_3_man_1.png)

*man 2 open*

![API Linux 7 3 man 2](screens/API_Linux_7_3_man_2.png)

*man 3 printf*

![API Linux 7 3 man 3](screens/API_Linux_7_3_man_3.png)

*man 3 malloc*

![API Linux 7 3 man 4](screens/API_Linux_7_3_man_4.png)

*man 1 ls*

![API Linux 7 3 man 5](screens/API_Linux_7_3_man_5.png)

---

## Вывод

Я выполнила практическую работу по API Linux: собрала и запустила программы на C про процессы, файлы, память, каналы, сигналы, сокеты и каталоги, посмотрела системные вызовы через strace и открыла справку в man. ltrace в ROSA установить не получилось.
