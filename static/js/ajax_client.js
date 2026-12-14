function getCSRFToken() { // достаем CSRF-токен из скрытого поля на странице
    return document.getElementById('global-csrf').value;
}

document.addEventListener('click', function(e) { // слушаем клики на всей странице
    const favBtn = e.target.closest('.ajax-fav-btn'); // ищем кнопку избранного среди родителей клика
    if (!favBtn) return; // если кликнули не по сердечку — выходим

    e.preventDefault(); // отменяем стандартный переход по ссылке
    const url = favBtn.getAttribute('href'); // берем URL из атрибута href
    const icon = favBtn.querySelector('i'); // находим саму иконку сердца внутри ссылки

    fetch(url, { // отправляем асинхронный запрос на сервер
        headers: { 'X-Requested-With': 'XMLHttpRequest' }
    })
    .then(res => res.json()) // парсим JSON-ответ сервера
    .then(data => { // обрабатываем полученные данные
        if (data.success) { // если сервер ответил успешно
            const favBadge = document.getElementById('navbar-fav-badge'); // ищем счетчик в шапке
            if (favBadge) { // если счетчик найден
                favBadge.textContent = data.total_favorites; // обновляем цифру
                favBadge.style.display = data.total_favorites > 0 ? 'inline-block' : 'none'; // прячем если 0
            }

            if (data.is_favorite) { // если товар добавлен в избранное
                icon.className = 'bi bi-heart-fill text-danger fs-5'; // красим сердце в красный
            } else { // если товар удален из избранного
                icon.className = 'bi bi-heart text-secondary fs-5'; // возвращаем серый контур

                const favCardCol = favBtn.closest('.favorite-card-col'); // проверяем, на странице ли избранного мы
                if (favCardCol) { // если это страница избранного
                    favCardCol.style.transition = 'all 0.3s ease'; // задаем плавный переход
                    favCardCol.style.opacity = '0'; // делаем карточку прозрачной
                    favCardCol.style.transform = 'scale(0.8)'; // немного уменьшаем размер
                    setTimeout(() => { // ждем окончания анимации
                        favCardCol.remove(); // удаляем карточку из DOM
                        const pageCount = document.getElementById('favorites-page-total'); // ищем счетчик на странице
                        if (pageCount) { // если счетчик найден
                            pageCount.textContent = data.total_favorites; // обновляем общее количество
                        }
                        if (data.total_favorites === 0) { // если удалили последний товар
                            location.reload(); // перезагружаем страницу, чтобы показать заглушку
                        }
                    }, 300); // задержка 300 мс
                }
            }
        }
    })
    .catch(err => console.error('Ошибка избранного:', err));
});

document.addEventListener('submit', function(e) { // слушаем отправку форм на странице
    const cartForm = e.target.closest('.ajax-add-to-cart'); // проверяем, форма ли это корзины
    if (!cartForm) return; // если это остальные формы (поиск, фильтры) не трогаем

    e.preventDefault(); // отменяем перезагрузку страницы
    const btn = cartForm.querySelector('button[type="submit"]'); // находим кнопку отправки
    const formData = new FormData(cartForm); // собираем все поля формы и CSRF
    formData.append('ajax', '1'); // добавляем флаг AJAX-запроса

    fetch(cartForm.action, { // отправляем POST-запрос на сервер
        method: 'POST',
        headers: { 'X-Requested-With': 'XMLHttpRequest' },
        body: formData
    })
    .then(res => res.json()) // читаем JSON-ответ
    .then(data => { // обрабатываем результат
        if (data.success) { // если товар успешно добавлен
            const badge = document.getElementById('navbar-cart-badge'); // ищем счетчик корзины в шапке
            if (badge) { // если элемент найден
                badge.textContent = data.cart_total_items; // ставим новое количество
                badge.style.display = data.cart_total_items > 0 ? 'inline-block' : 'none'; // показываем значок, если больше 0
            }

            const isFullWidth = btn.classList.contains('w-100'); // проверяем ширину нажатой кнопки
            const isLarge = btn.classList.contains('btn-lg'); // проверяем крупный ли размер

            let linkClass = 'btn btn-success fw-semibold '; // базовый класс зеленой кнопки
            let text = '<i class="bi bi-check-lg"></i>'; // иконка галочки по умолчанию

            if (isLarge) { // если была большая кнопка (карточка товара)
                linkClass += 'btn-lg px-4'; // сохраняем крупный размер
                text = '<i class="bi bi-check-lg me-2"></i>В корзине'; // текст с отступом
            } else if (isFullWidth) { // если была широкая кнопка (избранное/рекомендации)
                linkClass += 'btn-sm w-100'; // делаем ссылку на всю ширину
                text = '<i class="bi bi-check-lg me-1"></i>В корзине'; // компактный текст
            } else { // если была маленькая иконка в каталоге
                linkClass += 'btn-sm'; // оставляем компактный размер
            }

            cartForm.outerHTML = `<a href="/cart/" class="${linkClass}" title="Товар уже в корзине (перейти)">${text}</a>`; // меняем форму на ссылку в корзину
        }
    })
    .catch(err => console.error('Ошибка добавления в корзину:', err));
});