"""
EventEmitter - система событий для бота

Позволяет подписываться на события и реагировать на них.

Пример:
    bot = Bot()
    
    @bot.on("spawn")
    def when_spawned():
        print("Я заспавнился!")
    
    @bot.on("chat")
    def when_chat(message):
        print(f"Сообщение: {message}")
"""

from typing import Callable, Dict, List, Any


class EventEmitter:
    """Базовый класс для работы с событиями"""
    
    def __init__(self):
        # Словарь: имя события -> список обработчиков
        self._handlers: Dict[str, List[Callable]] = {}
    
    def on(self, event_name: str, handler: Callable = None) -> Callable:
        """
        Регистрирует обработчик события.
        
        Можно использовать как декоратор:
            @bot.on("spawn")
            def on_spawn():
                print("Spawned!")
        
        Или как метод:
            bot.on("spawn", my_function)
        
        Аргументы:
            event_name: имя события ("spawn", "death", "chat", и т.д.)
            handler: функция-обработчик (опционально при использовании как декоратор)
        """
        def decorator(fn: Callable) -> Callable:
            # Создаём список если его нет
            if event_name not in self._handlers:
                self._handlers[event_name] = []
            
            # Добавляем обработчик
            self._handlers[event_name].append(fn)
            
            return fn
        
        # Если handler передан напрямую — регистрируем его
        if handler is not None:
            return decorator(handler)
        
        # Иначе возвращаем декоратор
        return decorator
    
    def off(self, event_name: str, handler: Callable) -> None:
        """
        Удаляет обработчик события
        
        Аргументы:
            event_name: имя события
            handler: функция которую нужно удалить
        """
        if event_name in self._handlers:
            try:
                self._handlers[event_name].remove(handler)
            except ValueError:
                pass  # Обработчик не найден — игнорируем
    
    def emit(self, event_name: str, *args, **kwargs) -> None:
        """
        Вызывает все обработчики события
        
        Аргументы:
            event_name: имя события
            *args, **kwargs: аргументы для передачи обработчикам
        """
        if event_name not in self._handlers:
            return
        
        for handler in self._handlers[event_name]:
            try:
                handler(*args, **kwargs)
            except Exception as e:
                print(f"[EVENT ERROR] Ошибка в обработчике '{event_name}': {e}")
    
    def once(self, event_name: str, handler: Callable = None) -> Callable:
        """
        Регистрирует одноразовый обработчик.
        После первого вызова обработчик удаляется.
        
        Пример:
            @bot.once("spawn")
            def first_spawn():
                print("Это выведется только один раз!")
        """
        def decorator(fn: Callable) -> Callable:
            def wrapper(*args, **kwargs):
                # Удаляем себя после вызова
                self.off(event_name, wrapper)
                # Вызываем оригинальную функцию
                return fn(*args, **kwargs)
            
            # Регистрируем обёртку
            self.on(event_name, wrapper)
            return fn
        
        if handler is not None:
            return decorator(handler)
        
        return decorator
    
    def listeners(self, event_name: str) -> List[Callable]:
        """Возвращает список обработчиков события"""
        return self._handlers.get(event_name, []).copy()
    
    def clear(self, event_name: str = None) -> None:
        """
        Удаляет обработчики
        
        Аргументы:
            event_name: имя события (если None — удаляет все)
        """
        if event_name is None:
            self._handlers.clear()
        elif event_name in self._handlers:
            del self._handlers[event_name]