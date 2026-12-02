const apiUrl = (path) => `/api${path}`;

export const getAdminSessionUrl = () => apiUrl('/admin/session');
export const getAdminLoginUrl = () => apiUrl('/admin/login');
export const getAdminLogoutUrl = () => apiUrl('/admin/logout');
export const getStaffUrl = () => apiUrl('/staff');
export const getSetAllUrl = () => apiUrl('/set-all');
export const getPulseSubmissionsUrl = () => apiUrl('/pulse/submissions');
export const getPulseStandingsUrl = () => apiUrl('/pulse/standings');
export const getPulseStatisticsUrl = () => apiUrl('/pulse/statistics');
export const getUnfreezeLogsUrl = () => apiUrl('/unfreeze/get-logs');
const unfreezeLogUrl = (path, freezeMinutes) => apiUrl(freezeMinutes === '' || freezeMinutes == null
  ? path
  : `${path}?${new URLSearchParams({ freeze_minutes: freezeMinutes })}`);
export const getUnfreezeUploadUrl = (freezeMinutes) => unfreezeLogUrl('/unfreeze/load-logs', freezeMinutes);
export const getSarisConverterUrl = (freezeMinutes) => unfreezeLogUrl('/utils/map-codeforces-log-into-saris', freezeMinutes);
