"""Builds the 767-300ER flight deck: the kit of build757.py with the other type set.   usage as there"""
import os,sys,runpy; os.environ['BO_FAM']='767'; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),'build757.py'),run_name='__main__')
