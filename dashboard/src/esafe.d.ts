export {}

declare global {
	interface Window {
		socketio_port?: number
		esafe_cloud_enabled?: boolean
		esafe_can_manage?: boolean
		esafe_brand?: string
	}
}
