/**
 * Validate email address
 */
export const isValidEmail = (email: string): boolean => {
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return emailRegex.test(email);
};

/**
 * Validate password strength
 * Minimum 8 characters, at least one uppercase, one lowercase, one number
 */
export const isValidPassword = (password: string): boolean => {
  const passwordRegex = /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)[a-zA-Z\d\W]{8,}$/;
  return passwordRegex.test(password);
};

/**
 * Validate URL
 */
export const isValidUrl = (url: string): boolean => {
  try {
    new URL(url);
    return true;
  } catch {
    return false;
  }
};

/**
 * Validate JSON string
 */
export const isValidJson = (str: string): boolean => {
  try {
    JSON.parse(str);
    return true;
  } catch {
    return false;
  }
};

/**
 * Validate UUID
 */
export const isValidUuid = (uuid: string): boolean => {
  const uuidRegex = /^[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;
  return uuidRegex.test(uuid);
};

/**
 * Validate device name (alphanumeric, dashes, underscores)
 */
export const isValidDeviceName = (name: string): boolean => {
  const nameRegex = /^[a-zA-Z0-9_-]{3,100}$/;
  return nameRegex.test(name);
};

/**
 * Validate telemetry key (alphanumeric, underscores)
 */
export const isValidTelemetryKey = (key: string): boolean => {
  const keyRegex = /^[a-zA-Z][a-zA-Z0-9_]{0,49}$/;
  return keyRegex.test(key);
};

/**
 * Validate phone number
 */
export const isValidPhone = (phone: string): boolean => {
  const phoneRegex = /^\+?[1-9]\d{1,14}$/;
  return phoneRegex.test(phone.replace(/[\s-()]/g, ''));
};

/**
 * Form validation helper
 */
export interface ValidationRule {
  required?: boolean;
  minLength?: number;
  maxLength?: number;
  pattern?: RegExp;
  custom?: (value: any) => boolean;
  message: string;
}

export interface ValidationErrors {
  [field: string]: string | undefined;
}

export const validateField = (
  value: any,
  rules: ValidationRule[]
): string | undefined => {
  for (const rule of rules) {
    if (rule.required && !value) {
      return rule.message;
    }
    if (rule.minLength && typeof value === 'string' && value.length < rule.minLength) {
      return rule.message;
    }
    if (rule.maxLength && typeof value === 'string' && value.length > rule.maxLength) {
      return rule.message;
    }
    if (rule.pattern && !rule.pattern.test(value)) {
      return rule.message;
    }
    if (rule.custom && !rule.custom(value)) {
      return rule.message;
    }
  }
  return undefined;
};

export const validateForm = <T extends Record<string, any>>(
  values: T,
  rules: { [K in keyof T]?: ValidationRule[] }
): ValidationErrors => {
  const errors: ValidationErrors = {};
  
  for (const field in rules) {
    const fieldRules = rules[field];
    if (fieldRules) {
      const error = validateField(values[field], fieldRules);
      if (error) {
        errors[field] = error;
      }
    }
  }
  
  return errors;
};

/**
 * Common validation rule sets
 */
export const commonRules = {
  required: (message = 'This field is required'): ValidationRule => ({
    required: true,
    message,
  }),
  email: (message = 'Invalid email address'): ValidationRule => ({
    custom: isValidEmail,
    message,
  }),
  password: (message = 'Password must be at least 8 characters with uppercase, lowercase, and number'): ValidationRule => ({
    custom: isValidPassword,
    message,
  }),
  minLength: (min: number, message?: string): ValidationRule => ({
    minLength: min,
    message: message || `Minimum ${min} characters required`,
  }),
  maxLength: (max: number, message?: string): ValidationRule => ({
    maxLength: max,
    message: message || `Maximum ${max} characters allowed`,
  }),
  url: (message = 'Invalid URL'): ValidationRule => ({
    custom: isValidUrl,
    message,
  }),
};
