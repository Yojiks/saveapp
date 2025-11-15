// Authentication service
const AuthService = {
  /**
   * Check if user is authenticated by making a simple API call
   * @returns {Promise<boolean>}
   */
  async isAuthenticated() {
    try {
      const res = await fetch('/api/categories/', { credentials: 'same-origin' });
      return res.status !== 403;
    } catch (e) {
      return false;
    }
  },

  /**
   * Register a new user
   * @param {string} username
   * @param {string} email
   * @param {string} password
   * @returns {Promise<object>}
   */
  async register(username, email, password) {
    const res = await fetch('/api/auth/register/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, email, password }),
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(JSON.stringify(err));
    }
    return await res.json();
  },

  /**
   * Login user (session-based)
   * @param {string} username
   * @param {string} password
   * @returns {Promise<boolean>}
   */
  async login(username, password) {
    const formData = new FormData();
    formData.append('username', username);
    formData.append('password', password);
    formData.append('csrfmiddlewaretoken', this.getCookie('csrftoken'));

    const res = await fetch('/login/', {
      method: 'POST',
      credentials: 'same-origin',
      body: formData,
    });
    return res.ok || res.status === 302; // 302 means redirect (login success)
  },

  /**
   * Logout user
   * @returns {Promise<void>}
   */
  async logout() {
    const res = await fetch('/logout/', {
      method: 'POST',
      credentials: 'same-origin',
      headers: { 'X-CSRFToken': this.getCookie('csrftoken') },
    });
    if (res.ok || res.status === 302) {
      location.href = '/login/';
    }
  },

  /**
   * Get CSRF token from cookies
   * @param {string} name
   * @returns {string|null}
   */
  getCookie(name) {
    let value = null;
    if (document.cookie && document.cookie !== '') {
      const cookies = document.cookie.split(';');
      for (let i = 0; i < cookies.length; i++) {
        const cookie = cookies[i].trim();
        if (cookie.substring(0, name.length + 1) === name + '=') {
          value = decodeURIComponent(cookie.substring(name.length + 1));
          break;
        }
      }
    }
    return value;
  },
};

// Initialize auth UI on page load
document.addEventListener('DOMContentLoaded', async function () {
  const isAuth = await AuthService.isAuthenticated();
  const authNav = document.getElementById('authNav');
  const guestNav = document.getElementById('guestNav');

  if (isAuth) {
    if (authNav) authNav.style.display = 'block';
    if (guestNav) guestNav.style.display = 'none';

    const logoutBtn = document.getElementById('logoutBtn');
    if (logoutBtn) {
      logoutBtn.addEventListener('click', async function () {
        await AuthService.logout();
      });
    }
  } else {
    if (authNav) authNav.style.display = 'none';
    if (guestNav) guestNav.style.display = 'flex';
  }
});
