export const MAX_RESUME_SIZE = 5 * 1024 * 1024;
export const ACCEPTED_RESUME_EXTENSIONS = ['.pdf', '.docx'];

export function validateResumeFile(file: File): string | null {
  const extension = file.name.toLowerCase().slice(file.name.lastIndexOf('.'));
  const allowedMimeTypes = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'];
  if (!ACCEPTED_RESUME_EXTENSIONS.includes(extension) || (file.type && !allowedMimeTypes.includes(file.type))) {
    return 'Please upload a PDF or DOCX file.';
  }
  if (file.size > MAX_RESUME_SIZE) return 'File size must be 5 MB or less.';
  if (file.size === 0) return 'The selected file is empty.';
  return null;
}
