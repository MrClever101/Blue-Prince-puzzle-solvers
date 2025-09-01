import enum
from typing import Literal, Callable
from dataclasses import dataclass
import copy

_box_colour = Literal["pink", "white", "black", "blue"]
_box_symbol = Literal["moon", "sun", "waves"]
_memo_colour = Literal["blue", "red", "green"]
_truth_value = Literal["True", "False", "Unknown"]

@dataclass
class BoxWithMemo():
    """Box class. Just contains memo statement, no rules.
    Attributes:
        box_colour (_box_colour): the colour of the box.
        symbol (_box_symbol): the symbol on the box.
        memo_colour (_memo_colour): the colour of the memo inside the box.
        statement (str): the statement on the memo.
        validity (_truth_value): the validity of the statement in the box.
    """
    box_colour: _box_colour 
    symbol: _box_symbol
    memo_colour: _memo_colour
    statement: str
    validity: _truth_value="Unknown"
    handwritten: bool = False
    call_condition: bool = True
@dataclass
class BoxWithRule(BoxWithMemo):
    """"Box class with rule. Box contains a rule which will decide if other boxes are True or False."""
    rule: Callable[[BoxWithMemo], bool] = None

@dataclass
class BoxWithCountingRule(BoxWithMemo):
    """Box class with counting rule. Box uses positional information within its rule, meaning it must be handled differently"""
    rule_bool: bool = True
    box_finder_function: Callable[[list[BoxWithMemo], int], list[BoxWithMemo]] = None

    def rule(self, box) -> None:
        """This method sets all boxes which meet the requirements of the rule to the appropriate validity value."""
        if box in self.boxes:
            return self.rule_bool
        return "Unknown"

    def get_boxes(self, boxes: list[BoxWithMemo], index: int) -> None:
        """This method finds the appropriate boxes which meet the criteria in the box finder function.
        Args:
            boxes: the list of boxes.
            index: the index of this box.
        """
        self.boxes = self.box_finder_function(boxes, index)
    
# the box finder functions have to be defined as functions
def get_previous_box(boxes: list[BoxWithMemo], index: int) -> list[BoxWithMemo]:
    """This function finds the previous box.
    Args:
        boxes: the list of boxes.
        index: the index of this box.
    """
    return [boxes[index-1]]

class GetNextNCriteria():
    def __init__(self, n: int, criteria_statement: Callable[[BoxWithMemo], bool] = lambda x: True):
        """

        Args:
            n: number of boxes.
            criteria statement: the criteria for determining if the box is counted.
         """
        self.n = n
        self.criteria = criteria_statement

    def __call__(self, boxes: list[BoxWithMemo], index: int) -> list[BoxWithMemo]:
        """This function finds the next n boxes which meet a certain criteria.
        Args:
            
            boxes: the list of boxes.
            index: the index of this box.
        """
        return_boxes = []
        counter = 0
        for box in boxes[index+1:]:
            if self.criteria(box):
                return_boxes.append(box)
                counter +=1
            if counter == self.n:
                break
        return return_boxes

boxes = [
    BoxWithRule("white", "moon", "green", "Green memos you find in this room will always be true.", rule=lambda x: "True" if x.box_colour=="green" else "Unknown"),
    BoxWithRule("blue", "moon", "blue", "Green memos in white boxes are always lies.", rule=lambda x: "False" if x.box_colour=="white" and x.memo_colour =="green" else "Unknown"),
    BoxWithMemo("blue", "sun", "green", "The true treasure of the trove is not in the house."),
    BoxWithCountingRule("white", "waves", "red", "The previous box in this room contained a true statement.", rule_bool=True, box_finder_function=get_previous_box),
    BoxWithMemo("white", "waves", "green", "Two realms have the same colour banner."),
    BoxWithRule("black", "moon", "green", "Boxes marked with moon always contain false statements.", rule=lambda x: "False" if x.symbol == "False" else "Unknown"),
    BoxWithMemo("white", "waves", "red", "The true treasure of the trove is not in this room."),
    BoxWithRule("black", "sun", "blue", "All boxes marked with sun contain true statements.", rule=lambda x: "True" if x.symbol == "sun" else "Unknown"),
    BoxWithRule("blue", "moon", "green", "Pink boxes with moon always contain false statements.", rule=lambda x: "False" if x.symbol == "moon" and x.box_colour == "pink" else "Unknown"),
    BoxWithMemo("pink", "moon", "green", "There is no realm that flies the white flag.", handwritten=True),
    BoxWithCountingRule("pink", "waves", "red", "The previous box in this room contained a true statement.", rule_bool=True, box_finder_function=get_previous_box),
    BoxWithMemo("black", "sun", "green", "You need a key to obtain the true treasure of the trove."),
    BoxWithRule("blue", "moon", "blue", "Blue boxes marked by waves contain false statements.", rule=lambda x: "False" if x.symbol == "waves" and x.box_colour == "blue" else "Unknown"),
    BoxWithRule("white", "waves", "red", "Green statements in blue boxes are sometimes false statements.", call_condition=False,rule=lambda x: "True" if x.box_colour == "blue" and x.memo_colour == "green" else "Unknown"), # This is an annoying statement so we have to set the call_condition to be False and change the statements to be inverted,
    BoxWithMemo("blue", "moon", "green", "Fenn Aries borders a poetic realm."),
    BoxWithMemo("white", "waves", "green", "It never rains in Arch Aries."),
    BoxWithRule("white", "sun", "blue", "green memos in pink boxes are always false.", rule=lambda x: "False" if x.box_colour == "pink" and x.memo_colour == "green" else "Unknown"),
    BoxWithMemo("pink", "moon", "green", "You have seen all of the memos in this room."),
    BoxWithCountingRule("blue", "sun", "blue", "The next four boxes marked by moon contain false statements.", rule_bool=False, box_finder_function=GetNextNCriteria(4)),
    BoxWithRule("pink", "waves", "green", "Red statements in blue boxes are always true.", handwritten=True, rule=lambda x: "true" if x.box_colour == "blue" and x.memo_colour == "red" else "Unknown"),
    BoxWithRule("black", "sun", "blue", "Handwritten green memos are always false but would be true if you changed one colour in the text.", rule=lambda x: "False" if x.handwritten and x.memo_colour == "green" else "Unknown"), # this is a rule but it's complicated so I'll handle it differently
    BoxWithCountingRule("white", "waves", "green", "The next three green memos in this room will all be true.", rule_bool=True, box_finder_function=GetNextNCriteria(3, lambda x: x.memo_colour == "green")),
    BoxWithMemo("black", "moon", "green", "As you have always expected there is more to the den than meets the eye."),
    BoxWithMemo("white", "sun", "blue", "The infinity symbol is used to denote the Unknown, death, and the number 8."),
    BoxWithMemo("white", "moon", "green", "There are three memos with false statements in the clocktower."),
    BoxWithMemo("pink", "waves", "green", "The true treasure of the trove is in the house."),
    BoxWithMemo("pink", "waves", "red", "No realm is spiritual."),
    BoxWithMemo("white", "moon", "red", "The last door of 8 is in the inner sanctum."),
    BoxWithMemo("pink", "moon", "green", "There is an antechamber lever hidden in the drawing room."),
    BoxWithMemo("white", "waves", "blue", "The Baron began and ended his travels in the same realm."),
    BoxWithMemo("black", "moon", "red", "Nuance is known to be a peaceful realm."),
    BoxWithMemo("blue", "moon", "red", "The sacred hour is not technically 'on the hour'.", handwritten=False),
    BoxWithMemo("blue", "moon", "blue", "The power must shift to castle.")

]
def validify_boxes(boxes: list[BoxWithMemo]) -> None:
    """This function determines the truth value for each box in a list of boxes.
    Args:
        boxes: the list of boxes.
    """
    # Keep track of the rules we need to keep track of
    rules = []

    # first do basic checks like if memos are red or blue and find all relevant boxes for the counting boxes
    for index, box in enumerate(boxes):
        if type(box) is BoxWithCountingRule:
            box.get_boxes(boxes, index)
        if box.memo_colour == "blue":
            if box.handwritten:
                box.validity = "False"
            else:
                box.validity = "True"
        elif box.memo_colour == "red":
            if box.handwritten:
                box.validity = "True"
            else:
                box.validity = "False"
        if (box.validity == "False" and box.call_condition == False or box.validity == "True" and box.call_condition == True) and (type(box) is BoxWithCountingRule or type(box) is BoxWithRule):
            rules.append(box)

    # while searching through the boxes, we repetitively update the validity of each box until we are done
    searching = True
    current_rules = copy.copy(rules)
    n_rules = len(rules)
    while searching:
        
        searching = False
        for box in boxes:
            if box.validity == "Unknown":
                for box_with_rule in current_rules:
                    validity = box_with_rule.rule(box)
                    if validity != "Unknown":
                        box.validity = validity
                        break
                if (box.validity == "False" and box.call_condition == False or box.validity == "True" and box.call_condition == True) and (type(box) is BoxWithCountingRule or type(box) is BoxWithRule):
                    searching = True
                    rules.append(box)
    current_rules = rules[n_rules:]
    n_rules = len(rules)

    # print all boxes
    for index, box in enumerate(boxes):
        print(f"box {index+1}:\n\t{box.statement}\n\tThis statement is {box.validity}")

    # note down the possible true cases relating to box 20
    for box in boxes:
        if box.memo_colour == "green" and box.handwritten:
            print(f"original false statement: \n\t{box.statement}")
            print("possible true statements:")
            c_lists = [["White", "Red", "Black", "Green", "Blue", "Pink"], ["white", "red", "black", "green", "blue", "pink"]]
            for c_list in c_lists: 
                for colour_1 in c_list:
                    if colour_1 in box.statement:
                        for colour_2 in c_list:
                            if colour_1 != colour_2:
                                print(f"\t {box.statement.replace(colour_1, colour_2)}")
            
            
if __name__ == "__main__":
    validify_boxes(boxes)