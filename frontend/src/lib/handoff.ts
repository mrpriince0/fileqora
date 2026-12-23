// Carries files dropped on the homepage to the tool page during client-side navigation.
let pending: File[] = [];
export const setPendingFiles = (files: File[]) => { pending = files; };
export const takePendingFiles = () => pending;
export const clearPendingFiles = () => { pending = []; };
