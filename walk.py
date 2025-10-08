import rclpy
from rclpy.node import Node
import time
import math
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan

PI = 3.1415926

class Walk(Node):
    def __init__(self):
        super().__init__('Walk')

        self.subscription = self.create_subscription(
            LaserScan,
            '/base_scan',
            self.sensor_callback,
            10)

        self.publisher = self.create_publisher(Twist, '/cmd_vel', 10)

        self.timer = self.create_timer(0.1, self.timer_callback)

        self.move_cmd = Twist()
        self.safe_distance = 2.0
        self.forward_speed = 200.0
        self.turn_speed = 20000 * PI # positive turn speed = left
        self.whiskers = [0,0,0]
        self.prev_dir = 1.0

        self.move_cmd.linear.x = 0.0
        self.move_cmd.angular.z = 0.0
        self.publisher.publish(self.move_cmd)

    def sensor_callback(self, msg):
        data = msg.ranges # msg.ranges is right to left
        print(f'Data: {len(data)}')

        space = int(len(data)/4)

        indexes = [n for n in range(space,4*space,space)]
        # print("Indexes: ", indexes)

        self.whiskers = [data[n] for n in indexes]

    def timer_callback(self):
        print("Whiskers: ", self.whiskers)
        if(self.whiskers[1] < 1.0):
            if(self.whiskers[0] < 0.5) and (self.whiskers[2] < 0.5):
                self.move_cmd.angular.z = self.prev_dir * self.turn_speed
            elif(self.whiskers[0] < 0.5):
                self.move_cmd.angular.z = self.turn_speed
                self.prev_dir = 1
            elif(self.whiskers[2] < 0.5):
                self.move_cmd.angular.z = - self.turn_speed
                self.prev_dir = -1
            else:
                self.move_cmd.angular.z = self.prev_dir * self.turn_speed
            self.move_cmd.linear.x = 0.0
        elif(self.whiskers[0] < .5) and (self.whiskers[2] < .5):
            # if self.whiskers[0] < self.whiskers[2]:
            #     self.move_cmd.angular.z = self.turn_speed
            #     self.prev_dir = 1.0
            # else:
            #     self.move_cmd.angular.z = -self.turn_speed
            #     self.prev_dir = -1.0
            self.move_cmd.angular.z = self.prev_dir * self.turn_speed
            self.move_cmd.linear.x = 0.0
        elif(self.whiskers[0] < .5):
            self.move_cmd.linear.x = 0.0
            self.move_cmd.angular.z = self.turn_speed
            self.prev_dir = 1.0
        elif(self.whiskers[2] < .5):
            self.move_cmd.linear.x = 0.0
            self.move_cmd.angular.z = - self.turn_speed
            self.prev_dir = -1.0
        # elif(self.whiskers[1] < 1.0):
        #     if(abs(self.whiskers[2] - self.whiskers[0]) > 2.5):
        #         if(self.whiskers[2] > self.whiskers[0]):
        #             self.move_cmd.angular.z = self.turn_speed
        #         else:
        #             self.move_cmd.angular.z = - self.turn_speed
        #     if(abs(self.whiskers[2] - self.whiskers[0]) < 1):
        #         self.move_cmd.angular.z = self.prev_dir * self.turn_speed
        #     elif self.whiskers[0] < self.whiskers[2]:
        #         self.move_cmd.angular.z = self.turn_speed
        #         self.prev_dir = 1.0
        #     else:
        #         self.move_cmd.angular.z = - self.turn_speed
        #         self.prev_dir = -1.0

            # self.move_cmd.linear.x = 0.0
        else:
            self.move_cmd.linear.x = self.forward_speed
            self.move_cmd.angular.z = 0.0

        # if self.whiskers[1] > 1.0:
        #     self.move_cmd.linear.x = self.forward_speed

        self.publisher.publish(self.move_cmd)
    
def main(args=None):
    rclpy.init(args=args)
    walk_node = Walk()
    rclpy.spin(walk_node)
    # walk_node.publisher.publish(Twist(0, 0))
    walk_node.destroy_node()
    rclpy.shutdown()
    
if __name__ == '__main__':
    main()