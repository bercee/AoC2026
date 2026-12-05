"""Advent of Code 2026 - Day 5"""
from itertools import combinations, product

from utils import blocks, grid, ints  # noqa: F401  (handy helpers, delete what you don't need)

# I refuse to clean this up

def simple(p: int):
    return lambda i: p if not i else int(i) * 10 + p

def mul(p: int):
    return lambda i: p * int(i)


# def mult(i: int, p: int) -> int:
    # pass

def divi(p: int):
    return lambda i: 0 if not i else int(i) // p

def change(p1: int, p2: int):
    return lambda i: int(str(i).replace(str(p1), str(p2)))

octa = lambda i: 0 if not i else int(oct(int(i))[2:])

bksp = lambda i: 0 if not i else int(i) // 10


def part1(lines: list[str]):

    # print(change(4, 5)("124124"))

    # return 0


    l = lines[0]
    d = l.split()

    lambdas = []
    lambda_names = []

    for dat in d:
        first = dat[1]
        second = dat[2]


        match first:
            case "*":
                lambdas.append(mul(int(dat[2])))
                # print(dat, "mul", dat[2])
                lambda_names.append(f"*{dat[2]}")

            case "o":
                lambdas.append(octa)
                # print(dat, "oct")
                lambda_names.append(f"oct")
            case "b":
                lambdas.append(bksp)
                # print(dat, "bksp")
                lambda_names.append(f"bksp")
            case "/":
                lambdas.append(divi(int(dat[2])))
                # print(dat, "divi", dat[2])
                lambda_names.append(f"/{dat[2]}")
            case _:
                match second:
                    case "]":
                        lambdas.append(simple(int(dat[1])))
                        # print(dat, "simple", dat[1])
                        lambda_names.append(f"+{dat[1]}")
                    case "-":
                        lambdas.append(change(int(dat[1]), int(dat[4])))
                        # print(dat, "change", dat[1], dat[4])
                        lambda_names.append(f"{dat[1]}->{dat[4]}")

    # print(len(lambdas))
    print(lambda_names)

    idxs = [i for i, j in enumerate(lambdas)]
    print(idxs)

    # print(list(product(range(2), repeat=3)))

    res = set()

    for seq_len in range(4):
        for combo in product(idxs, repeat=seq_len):
            # print(combo)
            print(list([lambda_names[i] for i in combo]))
            n = 0
            for i in combo:
                lam = lambdas[i]
                name = lambda_names[i]
                new_n = lam(n)
                # if n or new_n:
                print(f"{n} --> [{name}] --> {new_n}")
                # n = lam(new_n)
                n = new_n
                pass
            res.add(n)    
            


            # lam = lambdas[]

    return sum(res)
    # ll = sorted(list(res))
    # print(ll)
    # return sum(res)


    # tried 14408
    raise NotImplementedError





def part2(lines: list[str]):

    # print(change(4, 5)("124124"))

    # return 0


    l = lines[0]
    d = l.split()

    lambdas = []
    lambda_names = []

    for dat in d:
        first = dat[1]
        second = dat[2]


        match first:
            case "*":
                lambdas.append(mul(int(dat[2])))
                # print(dat, "mul", dat[2])
                lambda_names.append(f"*{dat[2]}")

            case "o":
                lambdas.append(octa)
                # print(dat, "oct")
                lambda_names.append(f"oct")
            case "b":
                lambdas.append(bksp)
                # print(dat, "bksp")
                lambda_names.append(f"bksp")
            case "/":
                lambdas.append(divi(int(dat[2])))
                # print(dat, "divi", dat[2])
                lambda_names.append(f"/{dat[2]}")
            case _:
                match second:
                    case "]":
                        lambdas.append(simple(int(dat[1])))
                        # print(dat, "simple", dat[1])
                        lambda_names.append(f"+{dat[1]}")
                    case "-":
                        lambdas.append(change(int(dat[1]), int(dat[4])))
                        # print(dat, "change", dat[1], dat[4])
                        lambda_names.append(f"{dat[1]}->{dat[4]}")


    found = set()

    def process(n: int) -> set[int]:
        res = set()
        for lam in lambdas:
            new_n = lam(n)
            if new_n < 10000:
                res.add(new_n)
        return res

    # for n in range(10000):
    found.update(process(0))
    


    size = len(found)


    for i in range(1000000):
        print(f"cycle {i}")
        start_size = len(found)
        for n in found.copy():
            found.update(process(n))
        end_size = len(found)

        print(start_size, end_size)
        if(start_size == end_size): 
            break



    # print(len(found))
    return(sum(found))

        
        


    # # print(len(lambdas))
    # print(lambda_names)

    # idxs = [i for i, j in enumerate(lambdas)]
    # print(idxs)

    # # print(list(product(range(2), repeat=3)))

    # res = set()

    # for seq_len in range(11):
    #     print(seq_len)
    #     for combo in product(idxs, repeat=seq_len):
    #         # print(combo)
    #         # print(list([lambda_names[i] for i in combo]))
    #         n = 0
    #         for i in combo:
    #             lam = lambdas[i]
    #             name = lambda_names[i]
    #             new_n = lam(n)
    #             # if n or new_n:
    #             # print(f"{n} --> [{name}] --> {new_n}")
    #             # n = lam(new_n)
    #             if new_n < 10000:
    #                 n = new_n
    #             pass
    #         res.add(n)    
            


    #         # lam = lambdas[]

    # return sum(res)
    # ll = sorted(list(res))
    # print(ll)
    # return sum(res)


    # tried 14408
    raise NotImplementedError
