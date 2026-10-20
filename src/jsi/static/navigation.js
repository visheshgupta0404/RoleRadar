'use strict';

// URL and session contracts, independent of DOM rendering and data fetching.
const RoleRadarNavigation = {
  pages: {
    '/': {id: 'home', title: 'Your next skill'},
    '/profile': {id: 'builder', title: 'My skills'},
    '/report': {id: 'workspace', title: 'My report'},
    '/skills': {id: 'skills-page', title: 'Skill demand'},
    '/jobs': {id: 'jobs-page', title: 'Job evidence'},
    '/about': {id: 'about-page', title: 'About the data'},
  },
  preferences(raw) {
    const defaults = {role: 'data', level: 'all', known: []};
    try {
      const value = JSON.parse(raw);
      if (!value || typeof value !== 'object') return defaults;
      return {
        role: ['data', 'ml'].includes(value.role) ? value.role : defaults.role,
        level: ['all', 'entry', 'senior', 'unspecified'].includes(value.level) ? value.level : defaults.level,
        known: Array.isArray(value.known)
          ? [...new Set(value.known.filter(id => typeof id === 'string' && /^[a-z][a-z0-9_]{0,49}$/.test(id)))].slice(0, 100)
          : [],
      };
    } catch { return defaults; }
  },
  parse(url) {
    const parsed = new URL(url, 'http://localhost');
    const preferences = this.preferences(JSON.stringify(Object.fromEntries(parsed.searchParams)));
    return {
      path: Object.hasOwn(this.pages, parsed.pathname) ? parsed.pathname : null,
      role: parsed.searchParams.has('role') ? preferences.role : null,
      level: parsed.searchParams.has('level') ? preferences.level : null,
      skill: parsed.pathname === '/jobs' ? parsed.searchParams.get('skill') : null,
    };
  },
  url(path, role = 'data', level = 'all', skill = null) {
    if (!Object.hasOwn(this.pages, path)) throw new Error('Unknown product route');
    if (['/', '/profile'].includes(path)) return path;
    const safe = this.preferences(JSON.stringify({role, level}));
    const params = new URLSearchParams({role: safe.role, level: safe.level});
    if (path === '/jobs' && typeof skill === 'string' && /^[a-z][a-z0-9_]{0,49}$/.test(skill)) params.set('skill', skill);
    return `${path}?${params}`;
  },
};

if (typeof module !== 'undefined') module.exports = RoleRadarNavigation;
