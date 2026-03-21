// project/mobile_app/services/api.js
import { BASE_URL } from '../App';

export const apiService = {
  /**
   * Layer 3: Visual Audit Submission
   * Sends the live-captured photo to the One-Shot Learning model
   */
  async uploadForAiAudit(productId, imageUri) {
    let formData = new FormData();
    formData.append('live_photo', {
      uri: imageUri,
      name: `audit_${productId}.jpg`,
      type: 'image/jpeg',
    });

    try {
      const response = await fetch(`${BASE_URL}/verify/${productId}`, {
        method: 'POST',
        body: formData,
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      return await response.json();
    } catch (error) {
      console.error("API Service Error:", error);
      throw error;
    }
  },

  /**
   * Fetches full supply chain history for a product ID
   */
  async getProductHistory(productId) {
    try {
      const response = await fetch(`${BASE_URL}/verify/${productId}`, {
        headers: { 'Accept': 'application/json' }
      });
      return await response.json();
    } catch (error) {
      throw error;
    }
  }
};