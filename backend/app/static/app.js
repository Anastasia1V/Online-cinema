const tokenKey = "onlineCinemaToken";
let accessToken = localStorage.getItem(tokenKey);
let movies = [];

const message = document.getElementById("message");

function showMessage(text, isError = false) {
  message.textContent = text;
  message.classList.toggle("error", isError);
}

async function api(path, options = {}) {
  const headers = { "Content-Type": "application/json" };
  if (accessToken) {
    headers.Authorization = `Bearer ${accessToken}`;
  }
  const request_options = {
    ...options,
    headers: { ...headers, ...options.headers },
  };
  const response = await fetch(path, request_options);
  const body = response.status === 204 ? null : await response.json();
  if (!response.ok) {
    const detail = body && body.detail ? body.detail : "Не удалось выполнить запрос";
    throw new Error(detail);
  }
  return body;
}

function formValues(form) {
  return Object.fromEntries(new FormData(form).entries());
}

function setSignedIn(value) {
  document.getElementById("auth-panel").classList.toggle("hidden", value);
  document.getElementById("signed-panel").classList.toggle("hidden", !value);
  document.getElementById("session-label").textContent = value ? "Вы вошли" : "Гость";
}

async function login(userName, password) {
  const data = await api("/auth/login", {
    method: "POST",
    body: JSON.stringify({ user_name: userName, password })
  });
  accessToken = data.access_token;
  localStorage.setItem(tokenKey, accessToken);
  await loadAccount();
  setSignedIn(true);
}

async function loadAccount() {
  const [profile, history, favorites, reviews, subscriptions, types] = await Promise.all([
    api("/my/profile"),
    api("/my/history?limit=10&sort_by=watched_at&order=desc"),
    api("/my/favorites?limit=10"),
    api("/my/reviews?limit=10"),
    api("/my/subscriptions?limit=10&sort_by=sub_start&order=desc"),
    api("/subscription-types?limit=50")
  ]);
  document.getElementById("profile-label").textContent =
    `${profile.display_name} · ${profile.user_email}`;
  renderSimpleList(
    "history-list",
    history,
    row => `Фильм #${row.movie_id} · ${new Date(row.watched_at).toLocaleString()}`,
  );
  renderFavorites(favorites);
  renderSimpleList(
    "reviews-list",
    reviews,
    row => `Фильм #${row.movie_id} · ${row.review_rating}/10 · ${row.review_title}`,
  );
  renderSimpleList("subscriptions-list", subscriptions, row =>
    `Подписка #${row.subscription_id} · ${row.sub_state} · до ${row.sub_end}`);

  const selector = document.getElementById("subscription-types");
  selector.replaceChildren();
  for (const item of types) {
    const option = document.createElement("option");
    option.value = item.type_id;
    option.textContent = `${item.type_name} · ${item.monthly_price}`;
    selector.append(option);
  }
}

function renderSimpleList(elementId, values, format) {
  const container = document.getElementById(elementId);
  container.replaceChildren();
  if (values.length === 0) {
    container.textContent = "Пока нет записей";
    return;
  }
  for (const value of values) {
    const item = document.createElement("div");
    item.textContent = format(value);
    container.append(item);
  }
}

function renderFavorites(values) {
  const container = document.getElementById("favorites-list");
  container.replaceChildren();
  if (values.length === 0) {
    container.textContent = "Пока нет записей";
    return;
  }
  for (const value of values) {
    const item = document.createElement("div");
    item.className = "favorite-item";
    const title = document.createElement("span");
    title.textContent = `Фильм #${value.movie_id}`;
    item.append(title);
    addButton(item, "Удалить", async () => {
      await api(`/my/favorites/${value.movie_id}`, {
        method: "DELETE"
      });
      await loadAccount();
      showMessage("Фильм удалён из избранного.");
    }, true);
    container.append(item);
  }
}

function addText(parent, tag, text) {
  const node = document.createElement(tag);
  node.textContent = text;
  parent.append(node);
  return node;
}

async function loadMovies(title = "") {
  const query = title ? `?title=${encodeURIComponent(title)}&limit=60` : "?limit=60";
  movies = await api(`/movies${query}`);
  const container = document.getElementById("movie-list");
  container.replaceChildren();
  for (const movie of movies) {
    const card = document.createElement("article");
    card.className = "movie-card";
    addText(card, "h3", movie.movie_title);
    const metadata = `${movie.release_year} · ${movie.movie_duration} мин. `
      + `${movie.age_restriction}+`;
    addText(card, "p", metadata).className = "movie-meta";
    const description = movie.movie_description || "Описание не добавлено";
    addText(card, "p", description).className = "movie-description";

    const actions = document.createElement("div");
    actions.className = "movie-buttons";
    addButton(actions, "В историю", async () => {
      await api("/my/history", {
        method: "POST",
        body: JSON.stringify({ movie_id: movie.movie_id })
      });
      await loadAccount();
      showMessage("Просмотр добавлен в историю.");
    });
    addButton(actions, "В избранное", async () => {
      await api(`/my/favorites/${movie.movie_id}`, { method: "POST" });
      await loadAccount();
      showMessage("Фильм добавлен в избранное.");
    }, true);
    addButton(actions, "Оценить", async () => {
      const ratingText = window.prompt("Оценка от 1 до 10:", "8");
      if (ratingText === null) return;
      const rating = Number(ratingText);
      if (!Number.isInteger(rating) || rating < 1 || rating > 10) {
        showMessage("Оценка должна быть целым числом от 1 до 10.", true);
        return;
      }
      const reviewTitle = window.prompt("Краткий заголовок отзыва:", "Понравилось");
      if (!reviewTitle) return;
      await api(`/my/reviews/${movie.movie_id}`, {
        method: "POST",
        body: JSON.stringify({ review_rating: rating, review_title: reviewTitle })
      });
      await loadAccount();
      showMessage("Отзыв сохранён.");
    }, true);
    card.append(actions);
    container.append(card);
  }
}

function addButton(container, title, action, secondary = false) {
  const button = document.createElement("button");
  button.type = "button";
  button.textContent = title;
  if (secondary) button.className = "secondary";
  button.addEventListener("click", async () => {
    try {
      if (!accessToken) throw new Error("Сначала войдите или зарегистрируйтесь.");
      await action();
    } catch (error) {
      showMessage(error.message, true);
    }
  });
  container.append(button);
}

document.getElementById("register-form").addEventListener("submit", async event => {
  event.preventDefault();
  const form = event.currentTarget;
  const values = formValues(form);
  try {
    await api("/auth/register", { method: "POST", body: JSON.stringify(values) });
    await login(values.user_name, values.password);
    form.reset();
    showMessage("Аккаунт создан. Вы вошли в систему.");
  } catch (error) {
    showMessage(error.message, true);
  }
});

document.getElementById("login-form").addEventListener("submit", async event => {
  event.preventDefault();
  const form = event.currentTarget;
  const values = formValues(form);
  try {
    await login(values.user_name, values.password);
    form.reset();
    showMessage("Вы вошли в систему.");
  } catch (error) {
    showMessage(error.message, true);
  }
});

document.getElementById("logout-button").addEventListener("click", () => {
  accessToken = null;
  localStorage.removeItem(tokenKey);
  setSignedIn(false);
  showMessage("Вы вышли из системы.");
});

document.getElementById("search-form").addEventListener("submit", async event => {
  event.preventDefault();
  const values = formValues(event.currentTarget);
  try {
    await loadMovies(values.title.trim());
  } catch (error) {
    showMessage(error.message, true);
  }
});

document.getElementById("subscription-form").addEventListener("submit", async event => {
  event.preventDefault();
  const values = formValues(event.currentTarget);
  try {
    await api("/my/subscriptions", {
      method: "POST",
      body: JSON.stringify({ type_id: Number(values.type_id), months: Number(values.months) })
    });
    await loadAccount();
    showMessage("Подписка оформлена.");
  } catch (error) {
    showMessage(error.message, true);
  }
});

async function start() {
  try {
    await loadMovies();
    if (accessToken) {
      await loadAccount();
      setSignedIn(true);
    }
  } catch (error) {
    accessToken = null;
    localStorage.removeItem(tokenKey);
    setSignedIn(false);
    showMessage(error.message, true);
  }
}

start();
