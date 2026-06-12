export type PaymentStatus = "PENDING" | "SUCCESS" | "FAILED" | "CANCELLED";

export type PaymentProvider = "VNPAY";

export type PaymentTransaction = {
  id: number;
  user_id: number;
  order_id: number;
  amount: string;
  provider: PaymentProvider;
  status: PaymentStatus;
  vnp_txn_ref: string;
  vnp_transaction_no: string | null;
  vnp_response_code: string | null;
  vnp_transaction_status: string | null;
  payment_url: string | null;
  paid_at: string | null;
  created_at: string;
  updated_at: string;
};

export type VNPayReturnResult = {
  success: boolean;
  message?: string;
  payment_status: PaymentStatus | null;
  order_id: number | null;
  order_confirmed?: boolean;
};

