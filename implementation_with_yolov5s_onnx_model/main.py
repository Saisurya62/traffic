
import sys
import argparse
import pathlib
import os
# Add the common directory to sys.path robustly
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMMON_DIR = os.path.join(BASE_DIR, 'common')
if COMMON_DIR not in sys.path:
	sys.path.insert(0, COMMON_DIR)

import cv2
import utils as util
import time
import numpy as np


def main(sources):
	# Get project root directory
	PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
	# Read image from each lanes video source
	vs  = cv2.VideoCapture(os.path.join(PROJECT_ROOT, "datas", sources[0]))
	vs2 = cv2.VideoCapture(os.path.join(PROJECT_ROOT, "datas", sources[1]))
	vs3 = cv2.VideoCapture(os.path.join(PROJECT_ROOT, "datas", sources[2]))
	vs4 = cv2.VideoCapture(os.path.join(PROJECT_ROOT, "datas", sources[3]))

	# Creates a network given yolov5s model
	net = cv2.dnn.readNet(os.path.join(PROJECT_ROOT, "models", "yolov5s.onnx"))
	# Force CPU backend/target for compatibility
	net.setPreferableBackend(cv2.dnn.DNN_BACKEND_DEFAULT)
	net.setPreferableTarget(cv2.dnn.DNN_TARGET_CPU)
	ln = net.getUnconnectedOutLayersNames() # returns the name of output layer

	#initial configuration of each lanes order
	lanes = util.Lanes([util.Lane("","",1),util.Lane("","",3),util.Lane("","",4),util.Lane("","",2),])
	wait_time=0

	while True:

		# read the next frame from the 
		(success, frame) = vs.read()
		(success, frame2) = vs2.read()
		(success, frame3) = vs3.read()
		(success, frame4) = vs4.read()
		# if the frame was not successfuly captured, then we have reached the end
		# of the stream or there is disconnection
		if not success:
		        break
		# assigns each lane its corresponding frame, skip if frame is empty
		for i, lane in enumerate(lanes.getLanes()):
			if lane.lane_number == 1:
				lane.frame = frame if frame is not None and hasattr(frame, 'shape') else None
			elif lane.lane_number == 2:
				lane.frame = frame2 if frame2 is not None and hasattr(frame2, 'shape') else None
			elif lane.lane_number == 3:
				lane.frame = frame3 if frame3 is not None and hasattr(frame3, 'shape') else None
			elif lane.lane_number == 4:
				lane.frame = frame4 if frame4 is not None and hasattr(frame4, 'shape') else None

		# Skip processing if any lane frame is empty
		if any(lane.frame is None for lane in lanes.getLanes()):
			print("Empty frame detected, skipping this iteration.")
			continue
		start = time.time()
		lanes = util.final_output(net, ln, lanes)  # returns lanes object with processed frame
		end = time.time()
		print("total processing:" + str(end - start))
		if wait_time <= 0:
			images_transition = util.display_result(wait_time, lanes)
			if images_transition is not None and hasattr(images_transition, 'shape'):
				final_image = cv2.resize(images_transition, (1020, 720))
				cv2.imshow("f", final_image)
				cv2.waitKey(100)
			wait_time = util.schedule(lanes)  # returns waiting duration of each lane
		images_scheduled = util.display_result(wait_time, lanes)
		if images_scheduled is not None and hasattr(images_scheduled, 'shape'):
			final_image = cv2.resize(images_scheduled, (1020, 720))
			cv2.imshow("f", final_image)
			cv2.waitKey(1)
		wait_time = wait_time - 1

if __name__=="__main__":
	parser = argparse.ArgumentParser(description="Determines duaration based on car count on images")
	parser.add_argument("--sources", help="video feeds to be infered on, the videos must reside in the datas folder", type=str, default="video1.mp4,video5.mp4,video2.mp4,video3.mp4")
	args = parser.parse_args()

	sources = args.sources
	sources = sources.split(",")
	print(type(sources))
	main(sources)